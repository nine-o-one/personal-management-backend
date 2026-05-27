import uuid
from datetime import datetime, timedelta
import bcrypt
import jwt
from sqlalchemy import select
from app.models.user import User

class AuthService:
    def __init__(self, db_session_factory, jwt_secret: str, jwt_expires_in: int):
        self.db_session_factory = db_session_factory
        self.jwt_secret = jwt_secret
        self.jwt_expires_in = jwt_expires_in

    def register(self, username, password):
        """Registers a new user after checking if the username already exists."""
        if not username or not password:
            raise ValueError("Username and password are required.")

        with self.db_session_factory() as session:
            # Check if user already exists
            existing_user = session.execute(
                select(User).where(User.username == username)
            ).scalar_one_or_none()

            if existing_user:
                raise ValueError("Username is already taken.")

            # Hash the password
            password_bytes = password.encode('utf-8')
            salt = bcrypt.gensalt()
            password_hash = bcrypt.hashpw(password_bytes, salt).decode('utf-8')

            new_user = User(
                username=username,
                password_hash=password_hash
            )
            session.add(new_user)
            session.commit()
            return new_user.to_dict()

    def login(self, username, password):
        """Validates credentials and returns a JWT access token if valid."""
        if not username or not password:
            raise ValueError("Username and password are required.")

        with self.db_session_factory() as session:
            user = session.execute(
                select(User).where(User.username == username)
            ).scalar_one_or_none()

            if not user:
                raise ValueError("Invalid username or password.")

            # Check password hash
            password_bytes = password.encode('utf-8')
            hash_bytes = user.password_hash.encode('utf-8')
            if not bcrypt.checkpw(password_bytes, hash_bytes):
                raise ValueError("Invalid username or password.")

            # Generate JWT
            token = self.generate_token(user.id)
            return {
                "token": token,
                "user": user.to_dict()
            }

    def generate_token(self, user_id: uuid.UUID) -> str:
        """Generates a JWT token for the given user_id."""
        payload = {
            "sub": str(user_id),
            "iat": datetime.utcnow(),
            "exp": datetime.utcnow() + timedelta(seconds=self.jwt_expires_in)
        }
        return jwt.encode(payload, self.jwt_secret, algorithm="HS256")

    def verify_token(self, token: str) -> Optional[uuid.UUID]:
        """Decodes and verifies a JWT token. Returns the user_id if valid."""
        try:
            payload = jwt.decode(token, self.jwt_secret, algorithms=["HS256"])
            return uuid.UUID(payload["sub"])
        except (jwt.ExpiredSignatureError, jwt.InvalidTokenError, ValueError):
            return None

    def get_user_by_id(self, user_id: uuid.UUID) -> Optional[dict]:
        """Retrieves user profile data from the database."""
        with self.db_session_factory() as session:
            user = session.get(User, user_id)
            return user.to_dict() if user else None
