# Personal Management Backend API

This is the backend API for your **Personal Management Application**, built with **Python 3.14**, **Flask**, **SQLAlchemy 2.0**, and **PostgreSQL**. It features custom dependency injection, JWT session security, and artificial intelligence-driven text classification via the **Google Gemini API**.

---

## Key Features

1. **Finance Management**:
   - Tracking of income and expenses.
   - Customized categories and subcategories per user.
   - Filter transactions by type, date ranges, and categories.
2. **Health & Training Tracker**:
   - Gym strength catalog (exercises, targeted muscle groups, machine names).
   - Log workout sessions and individual sets (weight, repetitions, perceived effort/RPE).
   - Retrieve chronological **weight lifting history** for specific exercises to monitor strength progression.
   - Log cardio activities (running, trail running, cycling) including distance, duration, average/max heart rates, perceived effort, and trail-specific **elevation gain**.
   - Track running shoes mileage automatically with logs.
3. **Diary & Natural Language Analysis**:
   - Log multiple text diary entries (one primary entry per calendar date).
   - Integrates with the **Google Gemini API** to automatically perform NLP analysis:
     - Sentiment classification (positive, neutral, negative) and a numerical score (-1.0 to 1.0).
     - Category classification (e.g. Work, Family, Health, Personal).
     - Automated keyword/tag extraction.
   - Search/filter diary entries by sentiment, category, or tags using Postgres GIN JSONB index queries.
4. **Interactive Swagger Documentation**:
   - Fully documented endpoints via Flasgger OpenAPI integration.
   - Supports Bearer token authorization natively from the browser UI.

---

## Project Structure

The project uses a clean **modular and service-layered** layout:

```
personal_managemenr_backend/
├── app/
│   ├── __init__.py          # Flask application factory & extension setups (Swagger)
│   ├── config.py            # Loads configuration from environment variables
│   ├── containers.py        # Lightweight, pure-Python Dependency Injection container
│   ├── database.py          # SQLAlchemy 2.0 connection engine and scoped sessions
│   ├── models/              # Database schema definitions
│   │   ├── base.py          # Declarative Base
│   │   ├── user.py          # Users credentials and bcrypt password hashes
│   │   ├── finance.py       # Categories, subcategories, and transactions
│   │   ├── health.py        # Gym sessions, sets, cardio logs, and shoe tracker
│   │   └── diary.py         # Diary entries and Gemini-driven analysis report
│   ├── services/            # Business logic and external API clients
│   │   ├── auth_service.py  # Bcrypt security, token verification, profile loading
│   │   ├── finance_service.py
│   │   ├── health_service.py
│   │   ├── diary_service.py
│   │   └── nlp_service.py   # Gemini API client for structured JSON analysis
│   └── modules/             # Presentation layers, blueprints, and decorators
│       ├── decorators.py    # Custom JWT @token_required wrapper
│       ├── auth/            # Auth controllers and documentation
│       ├── finance/         # Finance controllers
│       ├── health/          # Health, gym, and running controllers
│       └── diary/           # Diary and NLP search controllers
├── README.md                # Project documentation
├── requirements.txt         # Project package dependencies
├── run.py                   # Dev server runner
├── seed.py                  # Database auto-builder and initial data loader
└── .env.example             # Configuration template
```

---

## Python 3.14 Compatibility Solved

This repository includes critical workarounds that enable running on modern **Python 3.14** environments:
- **SQLAlchemy 2.0.50 Upgrade**: Avoids the `__firstlineno__` initialization error present in earlier releases.
- **Protobuf C-Extension Bypass**: Intercepts the loading of the compiled `google._upb._message` C-extension by setting it to `None` in `sys.modules` at startup. This safely falls back to a pure-Python Protobuf implementation, bypassing the C-API metaclass compiler crash.
- **Custom DI Container**: Avoids compiled packages like `dependency-injector` that crash without gcc/compile tools on Python 3.14.

---

## Quick Start Setup

### 1. Configure the Environment
Create your `.env` file from the example:
```bash
cp .env.example .env
```
Open `.env` and fill in your details:
- **Postgres settings**: Define your remote PostgreSQL server IP, port, database name, user, and password.
- **Gemini settings**: Add your `GEMINI_API_KEY` to enable the diary NLP capabilities.
- **Security**: Generate a secure string for `JWT_SECRET`.

### 2. Install Dependencies
Make sure you are inside your virtual environment and install packages:
```bash
source venv/bin/activate
pip install -r requirements.txt
```

### 3. Initialize and Seed the Database
Run the seed script to create all tables and load initial catalog data:
```bash
python seed.py
```
This script will:
- Connect to your Postgres instance and auto-create the schemas.
- Register a default test user: **`admin`** / **`password123`**.
- Load **12+ gym exercises** (Bench press, Squats, Pull-ups, etc.) into the exercise library.
- Load **Finance categories and subcategories** (Housing, Food, Entertainment, Salary).

### 4. Run the API Development Server
Start the server:
```bash
python run.py
```
The application will start running at **`http://localhost:5000`**.

---

## Interactive API Documentation (Swagger UI)

Once the server is running, navigate to:
👉 **`http://localhost:5000/apidocs/`**

### Testing endpoints directly from the browser:
1. Open `POST /api/auth/login`.
2. Click **Try it out** and run it using the credentials:
   ```json
   {
     "username": "admin",
     "password": "password123"
   }
   ```
3. Copy the JWT `"token"` from the response.
4. Click the green **Authorize** button at the top of the page.
5. In the input box, enter `Bearer <your_copied_token>` (ensure "Bearer" is written with a capital B and followed by a space).
6. Click **Authorize** and close the popup. All protected endpoints are now authorized for your browser session!
