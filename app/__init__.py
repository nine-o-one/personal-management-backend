from flask import Flask
from flasgger import Swagger
from app.config import Config
from app.containers import Container

# Import Base and all models to ensure they register on Base.metadata before table creation
from app.models.base import Base
from app.models.user import User
from app.models.finance import FinanceCategory, FinanceSubcategory, FinanceTransaction
from app.models.health import HealthExercise, HealthGymSession, HealthGymSet, HealthShoe, HealthCardioActivity
from app.models.diary import DiaryEntry, DiaryAnalysis

# Swagger UI configuration with JWT support
swagger_config = {
    "headers": [],
    "specs": [
        {
            "endpoint": 'apispec_1',
            "route": '/apispec_1.json',
            "rule_filter": lambda rule: True,
            "model_filter": lambda model: True,
        }
    ],
    "static_url_path": "/flasgger_static",
    "swagger_ui": True,
    "specs_route": "/apidocs/"
}

swagger_template = {
    "swagger": "2.0",
    "info": {
        "title": "Personal Management App API",
        "description": "API backend for Personal Management: Finance tracker, Gym/Cardio training logging, and Diary analysis.",
        "version": "1.0.0"
    },
    "securityDefinitions": {
        "Bearer": {
            "type": "apiKey",
            "name": "Authorization",
            "in": "header",
            "description": "JWT Authorization header using the Bearer scheme. Enter 'Bearer <your_token_here>' to authorize."
        }
    }
}

def create_app(config_class=Config) -> Flask:
    app = Flask(__name__)
    app.config.from_object(config_class)

    # Initialize Dependency Injection Container
    container = Container(config_class)
    app.container = container

    # Automatically create database tables if they do not exist
    with app.app_context():
        container.db.create_database(Base)

    # Register blueprints
    from app.modules.auth.routes import auth_bp
    from app.modules.finance.routes import finance_bp
    from app.modules.health.routes import health_bp
    from app.modules.diary.routes import diary_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(finance_bp)
    app.register_blueprint(health_bp)
    app.register_blueprint(diary_bp)

    # Setup Swagger UI
    Swagger(app, config=swagger_config, template=swagger_template)

    # Base route redirecting to documentation
    @app.route("/")
    def index():
        return {
            "message": "Welcome to the Personal Management API. Read documentation at /apidocs/",
            "docs": "/apidocs/"
        }

    return app
