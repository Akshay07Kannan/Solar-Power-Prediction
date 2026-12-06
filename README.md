
# ☀️ SolarVision — Solar Power Prediction System

An intelligent machine learning-based solar power prediction
and management platform for estimating AC and DC power
generation across two solar plants.

**B.Tech | SDC-I Academic Project | 2026–27**

## 🌐 Live Application

| Application | Link |
|---|---|
| Main Website | [SolarVision](https://akshay07kannan.github.io/Solar-Power-Prediction/) |
| Power Prediction | [Predict](https://akshay07kannan.github.io/Solar-Power-Prediction/predict.html) |
| Login and Registration | [Login](https://akshay07kannan.github.io/Solar-Power-Prediction/login.html) |
| Model Performance | [Performance](https://akshay07kannan.github.io/Solar-Power-Prediction/performance.html) |
| API Documentation | [Swagger UI](https://solar-power-prediction-pzq0.onrender.com/docs) |
| Streamlit Application | [ML Predictor](https://solar-power-ml-predictor.streamlit.app/) |

## 📌 Problem Statement

Solar power generation varies according to environmental
conditions, solar irradiation, temperature and time.

Accurate power estimation can support energy planning,
plant monitoring and operational decision-making.

SolarVision combines machine learning, database management,
role-based access and environmental validation into a
single web-based platform.

## 🎯 Project Objectives

- Predict AC and DC solar power generation.
- Support predictions for two solar plants.
- Compare predicted plant performance.
- Store and manage prediction history.
- Provide secure role-based access.
- Identify potentially inconsistent environmental inputs.
- Generate operational recommendations.
- Provide analytics and downloadable reports.

## 🚀 Key Features

### Machine Learning

- Four trained Random Forest regression models.
- Plant 1 AC power prediction.
- Plant 1 DC power prediction.
- Plant 2 AC power prediction.
- Plant 2 DC power prediction.
- Environmental and cyclical time-based features.

### User Management

- User registration and login.
- Argon2 password hashing.
- JWT-based authentication.
- Administrator and operator roles.
- Backend authorization and ownership checks.

### Prediction Management

- Create predictions.
- Retrieve prediction history.
- Update existing predictions.
- Delete prediction records.
- Filter predictions by solar plant.
- Export prediction history as CSV.

### Analytics

- Total prediction count.
- Latest AC and DC power estimates.
- Recent prediction visualization.
- Average predicted AC power comparison.
- Model performance evaluation page.

### Intelligent Environmental Validation

- Zero irradiation produces zero expected solar generation.
- Negative irradiation is rejected.
- Invalid temperature ranges are rejected.
- Unusual nighttime irradiation generates warnings.
- High module temperature generates warnings.
- Potential sensor inconsistencies are identified.
- Environmental recommendations are displayed.

## 🏗️ System Architecture

```mermaid
flowchart TD
    A[User] --> B[GitHub Pages Frontend]
    B --> C[FastAPI Backend]
    C --> D[Authentication and Authorization]
    C --> E[Environmental Validation]
    E --> F[Feature Engineering]
    F --> G[Random Forest Models]
    G --> H[AC and DC Predictions]
    D --> I[(Cloud MySQL Database)]
    H --> I
    H --> J[Dashboard and Recommendations]
    I --> J
    J --> B
```

## 🛠️ Technology Stack

| Layer | Technology |
|---|---|
| Frontend | HTML, CSS, JavaScript |
| Backend | Python, FastAPI |
| Machine Learning | Scikit-learn |
| Algorithm | Random Forest Regression |
| Data Processing | Pandas, NumPy |
| Model Serialization | Joblib |
| Database | MySQL |
| Authentication | JWT, Argon2 |
| API Hosting | Render |
| Frontend Hosting | GitHub Pages |
| Additional Interface | Streamlit |
| Version Control | GitHub |

## 🧠 Machine Learning Algorithm

Random Forest Regression is an ensemble learning algorithm
that combines predictions from multiple decision trees.

Each tree learns relationships between environmental
conditions, time-based features and solar power generation.

The final prediction is calculated by averaging the
individual decision tree predictions.

### Input Features

| Feature | Description |
|---|---|
| AMBIENT_TEMPERATURE | Surrounding air temperature |
| MODULE_TEMPERATURE | Solar module temperature |
| IRRADIATION | Solar irradiation |
| HOUR | Hour of the day |
| MINUTE | Minute of the hour |
| MONTH | Month of the year |
| DAY_OF_YEAR | Day number within the year |
| HOUR_SIN | Cyclical hour sine feature |
| HOUR_COS | Cyclical hour cosine feature |
| DOY_SIN | Cyclical day sine feature |
| DOY_COS | Cyclical day cosine feature |

Cyclical encoding helps represent recurring daily and
seasonal patterns.

### Model Evaluation

The model performance page presents the recorded evaluation
metrics for the four deployed Random Forest models.

Evaluation metrics include:

- R-squared (R²)
- Mean Absolute Error (MAE)
- Root Mean Squared Error (RMSE)
- Cross-validation RMSE

[View Model Performance](https://akshay07kannan.github.io/Solar-Power-Prediction/performance.html)

## 🗄️ Database Design

The application uses a relational MySQL database.

### Users Table

| Column | Description |
|---|---|
| user_id | Primary key |
| name | Registered user name |
| email | Unique email address |
| password_hash | Hashed password |
| role | Administrator or operator |
| created_at | Account creation timestamp |

### Prediction History Table

| Column | Description |
|---|---|
| id | Primary key |
| user_id | Foreign key referencing users |
| plant | Selected solar plant |
| ambient_temperature | Ambient temperature |
| module_temperature | Module temperature |
| irradiation | Solar irradiation |
| prediction_datetime | Prediction date and time |
| predicted_ac_power | Estimated AC power |
| predicted_dc_power | Estimated DC power |
| created_at | Record creation timestamp |

### Entity Relationship Diagram

```mermaid
erDiagram
    USERS ||--o{ PREDICTION_HISTORY : creates

    USERS {
        int user_id PK
        varchar name
        varchar email UK
        varchar password_hash
        enum role
        timestamp created_at
    }

    PREDICTION_HISTORY {
        int id PK
        int user_id FK
        varchar plant
        double ambient_temperature
        double module_temperature
        double irradiation
        datetime prediction_datetime
        double predicted_ac_power
        double predicted_dc_power
        timestamp created_at
    }
```

The database implements primary keys, foreign keys,
unique email constraints and required fields.

## 👥 Stakeholder Roles

| Functionality | Operator | Administrator |
|---|---|---|
| Login | Yes | Yes |
| Generate predictions | Yes | Yes |
| View own predictions | Yes | Yes |
| View all users' predictions | No | Yes |
| Update own predictions | Yes | Yes |
| Delete own predictions | Yes | Yes |
| Manage other users' predictions | No | Yes |
| View analytics | Own records | All records |
| Export CSV | Own records | All records |

## 🔌 API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | / | Application information |
| GET | /health | Model health status |
| GET | /db-health | Database connectivity |
| POST | /predict | Public power prediction |
| POST | /auth/register | User registration |
| POST | /auth/login | User authentication |
| GET | /auth/me | Current user details |
| POST | /history/ | Create prediction |
| GET | /history/ | Retrieve predictions |
| PUT | /history/{id} | Update prediction |
| DELETE | /history/{id} | Delete prediction |

## 🔄 Application Workflow

1. Register or log in to SolarVision.
2. Select a solar plant.
3. Enter environmental parameters.
4. Select prediction date and time.
5. Validate the supplied inputs.
6. Generate cyclical time-based features.
7. Run the trained Random Forest models.
8. Display AC and DC power estimates.
9. Display environmental warnings and recommendations.
10. Save authenticated predictions to MySQL.
11. Update dashboard statistics and analytics.
12. Manage or export prediction history.

## 💡 Innovation

SolarVision extends a conventional machine learning
prediction project through:

- Multi-plant AC and DC power estimation.
- Rule-based physical consistency validation.
- Environmental anomaly warnings.
- Context-based operational recommendations.
- Secure multi-user prediction management.
- Integrated analytics and CSV reporting.
- Cloud-hosted frontend, backend and database.

## 🧪 Testing and Validation

| Test Case | Recorded Result |
|---|---|
| Model loading | Passed |
| Cloud database connectivity | Passed |
| User registration | Passed |
| User login | Passed |
| Authenticated prediction creation | Passed |
| Prediction retrieval | Passed |
| Prediction update API | Passed |
| Prediction deletion API | Passed |
| Administrator dashboard access | Passed |
| Zero irradiation handling | Passed |
| Negative irradiation rejection | Passed |
| Nighttime irradiation warning | Passed |
| Dashboard recommendation display | Passed |

Further testing includes cross-user authorization,
frontend CSV export, public-page warning display and
additional environmental scenarios.

## ⚙️ Local Installation

Clone the repository:

```bash
git clone https://github.com/Akshay07Kannan/Solar-Power-Prediction.git
cd Solar-Power-Prediction
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Configure the following environment variables:

```env
DB_HOST=your_database_host
DB_PORT=3306
DB_NAME=your_database_name
DB_USER=your_database_user
DB_PASSWORD=your_database_password
JWT_SECRET=your_secure_random_secret
```

Create the required MySQL tables before using
authenticated prediction management.

Start the FastAPI server:

```bash
uvicorn main:app --reload
```

Open API documentation:

```text
http://127.0.0.1:8000/docs
```

Run the Streamlit application separately using its
corresponding entry-point file.

Never commit actual database credentials or JWT secrets.

## ⚠️ Limitations

- Predictions depend on training data quality.
- Environmental warnings use heuristic thresholds.
- Nighttime validation is not location-specific.
- Predictions are estimates rather than live measurements.
- Power values retain the original dataset units.
- AC/DC measurement scales require further verification.
- Environmental recommendations are not permanently
  stored in the prediction history.
- Model metrics have not been recalculated after adding
  physical consistency post-processing.
- Live weather integration is not currently implemented.

## 🔮 Future Scope

- Real-time weather API integration.
- IoT-based solar plant monitoring.
- Automated fault detection.
- Location-specific sunrise and sunset validation.
- Energy generation forecasting.
- Automated PDF report generation.
- Model retraining with new operational data.
- Deployment across additional solar plants.

## 🎓 Academic Project

**Project:** Solar Power Prediction System

**Application:** SolarVision

**Course:** Skill Development Course – I

**Academic Year:** 2026–27

## 🌱 Conclusion

SolarVision demonstrates the integration of machine
learning, web development, relational databases,
authentication and intelligent environmental validation
into a practical solar energy management application.
