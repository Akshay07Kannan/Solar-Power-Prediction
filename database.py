import os
import mysql.connector


def get_db_connection():
    return mysql.connector.connect(
        host=os.environ["DB_HOST"],
        port=int(os.environ.get("DB_PORT", "3306")),
        database=os.environ["DB_NAME"],
        user=os.environ["DB_USER"],
        password=os.environ["DB_PASSWORD"],
        ssl_disabled=False,
        ssl_verify_cert=True,
        ssl_verify_identity=True,
        connection_timeout=30
    )
