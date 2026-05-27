import inspect
from functools import wraps
from flask import current_app
from app.database import Database
from app.services.nlp_service import NLPService

class Container:
    """
    Lightweight, pure-Python Dependency Injection Container.
    Manages singletons of services and DB connections.
    """
    def __init__(self, config):
        self.config = config
        self.db = Database(config.SQLALCHEMY_DATABASE_URL)
        self.nlp_service = NLPService(config.GEMINI_API_KEY)
        
        self._auth_service = None
        self._finance_service = None
        self._health_service = None
        self._diary_service = None

    @property
    def auth_service(self):
        if not self._auth_service:
            from app.services.auth_service import AuthService
            self._auth_service = AuthService(
                db_session_factory=self.db.session,
                jwt_secret=self.config.JWT_SECRET,
                jwt_expires_in=self.config.JWT_ACCESS_TOKEN_EXPIRES
            )
        return self._auth_service

    @property
    def finance_service(self):
        if not self._finance_service:
            from app.services.finance_service import FinanceService
            self._finance_service = FinanceService(db_session_factory=self.db.session)
        return self._finance_service

    @property
    def health_service(self):
        if not self._health_service:
            from app.services.health_service import HealthService
            self._health_service = HealthService(db_session_factory=self.db.session)
        return self._health_service

    @property
    def diary_service(self):
        if not self._diary_service:
            from app.services.diary_service import DiaryService
            self._diary_service = DiaryService(
                db_session_factory=self.db.session,
                nlp_service=self.nlp_service
            )
        return self._diary_service


def inject(f):
    """
    Decorator that inspects the parameter list of a function
    and injects matching properties from current_app.container.
    """
    sig = inspect.signature(f)

    @wraps(f)
    def decorated(*args, **kwargs):
        container = getattr(current_app, "container", None)
        if container:
            for name, param in sig.parameters.items():
                # If argument not provided, and is a property of Container
                if name not in kwargs and hasattr(container, name):
                    kwargs[name] = getattr(container, name)
        return f(*args, **kwargs)

    return decorated
