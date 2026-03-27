# Financial AI Backend

A complete production-ready FastAPI backend with clean architecture.

## Features
- JWT Authentication (Register, Login)
- PostgreSQL Integration via SQLAlchemy
- Pydantic models for data validation

## Setup Instructions

### 1. Database Setup
Ensure PostgreSQL is installed and running. Create a database named `financial_ai` or update the `.env` file credentials to match your local setup.
```bash
createdb financial_ai # or use pgAdmin to create it
```

### 2. Python Environment Setup
```bash
python -m venv venv
# On Windows
.\venv\Scripts\activate
# On macOS/Linux
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Run the Application
The app runs on host `0.0.0.0` and port `8000` by default.
```bash
uvicorn app.main:app --reload
```

## API Documentation
Once running, open your browser and navigate to the built-in Swagger UI:
- **Swagger Docs:** [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
- **Health Check:** [http://127.0.0.1:8000/health](http://127.0.0.1:8000/health)

## Usage Example
1. `POST /auth/register` to create a new user account.
2. `POST /auth/login` to authenticate and receive an `access_token` JWT.
3. Pass the JWT as a Bearer Token in the `Authorization` header.
4. `POST /portfolio` to create a new stock portfolio.
