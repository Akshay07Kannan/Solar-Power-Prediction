import os
import jwt
import mysql.connector

from datetime import datetime, timedelta, timezone
from fastapi import APIRouter, HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, Field
from pwdlib import PasswordHash
from database import get_db_connection

router = APIRouter(prefix="/auth", tags=["Authentication"])

password_hasher = PasswordHash.recommended()
security = HTTPBearer()

ALGORITHM = "HS256"
TOKEN_EXPIRY_HOURS = 24


class RegisterInput(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    email: str = Field(min_length=5, max_length=150)
    password: str = Field(min_length=8, max_length=128)


class LoginInput(BaseModel):
    email: str
    password: str


def create_token(user_id):
    payload = {
        "sub": str(user_id),
        "exp": datetime.now(timezone.utc)
        + timedelta(hours=TOKEN_EXPIRY_HOURS)
    }

    return jwt.encode(
        payload,
        os.environ["JWT_SECRET"],
        algorithm=ALGORITHM
    )


@router.post("/register", status_code=201)
def register(data: RegisterInput):
    email = data.email.strip().lower()
    name = data.name.strip()

    if not name or "@" not in email:
        raise HTTPException(
            status_code=400,
            detail="Invalid name or email"
        )

    hashed_password = password_hasher.hash(data.password)

    conn = get_db_connection()
    cursor = conn.cursor()

    try:
        cursor.execute(
            """
            INSERT INTO users
            (name, email, password_hash, role)
            VALUES (%s, %s, %s, %s)
            """,
            (name, email, hashed_password, "operator")
        )

        conn.commit()

        return {
            "message": "Registration successful",
            "user_id": cursor.lastrowid,
            "role": "operator"
        }

    except mysql.connector.IntegrityError as exc:
        conn.rollback()

        if exc.errno == 1062:
            raise HTTPException(
                status_code=409,
                detail="Email already registered"
            )

        raise HTTPException(
            status_code=500,
            detail="Registration failed"
        )

    finally:
        cursor.close()
        conn.close()


@router.post("/login")
def login(data: LoginInput):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    try:
        cursor.execute(
            """
            SELECT user_id, name, email,
                   password_hash, role
            FROM users
            WHERE email = %s
            """,
            (data.email.strip().lower(),)
        )

        user = cursor.fetchone()

        if not user or not password_hasher.verify(
            data.password,
            user["password_hash"]
        ):
            raise HTTPException(
                status_code=401,
                detail="Invalid email or password"
            )

        return {
            "message": "Login successful",
            "access_token": create_token(user["user_id"]),
            "token_type": "bearer",
            "user": {
                "user_id": user["user_id"],
                "name": user["name"],
                "email": user["email"],
                "role": user["role"]
            }
        }

    finally:
        cursor.close()
        conn.close()


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    try:
        payload = jwt.decode(
            credentials.credentials,
            os.environ["JWT_SECRET"],
            algorithms=[ALGORITHM],
            options={"require": ["exp", "sub"]}
        )

        user_id = int(payload["sub"])

    except (jwt.InvalidTokenError, ValueError, KeyError):
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired token"
        )

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    try:
        cursor.execute(
            """
            SELECT user_id, name, email, role
            FROM users
            WHERE user_id = %s
            """,
            (user_id,)
        )

        user = cursor.fetchone()

        if not user:
            raise HTTPException(
                status_code=401,
                detail="User not found"
            )

        return user

    finally:
        cursor.close()
        conn.close()


def require_admin(user=Depends(get_current_user)):
    if user["role"] != "admin":
        raise HTTPException(
            status_code=403,
            detail="Admin access required"
        )

    return user


@router.get("/me")
def profile(user=Depends(get_current_user)):
    return user
