from fastapi import Request, Depends

from app.repositories.user_repository import UserRepository
from app.repositories.task_repository import TaskRepository
from app.repositories.refresh_token_repository import RefreshTokenRepository
from app.services.task_service import TaskService
from app.services.user_service import UserService

from collections.abc import Generator
from sqlalchemy.orm import Session

from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.core.security import validate_access_token
from app.core.exceptions import AuthenticationError, AuthorizationError

from app.models.user import User


bearer_scheme = HTTPBearer()

def get_db(request: Request) -> Generator[Session, None, None]:
    session_factory = request.app.state.session_factory
    db = session_factory()
    try:
        yield db
    finally:
        db.close()

def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme), db: Session = Depends(get_db)):
    claims = validate_access_token(credentials.credentials)

    try:
        user_id = int(claims["sub"])

    except (KeyError, TypeError, ValueError) as exc:
        raise AuthenticationError("Invalid access token") from exc

    user = UserRepository(db).get_user(user_id)
    if user is None:
        raise AuthenticationError("Invalid access token")

    return user

def require_roles(*allowed_roles: str):
    def role_checker(current_user: User = Depends(get_current_user)):
        if current_user.role not in allowed_roles:
            raise AuthorizationError("Insufficient permissions")
    
    return role_checker

def get_user_service(request: Request, db: Session = Depends(get_db)) -> UserService:
    return UserService(
        user_repository=UserRepository(db),
        task_repository=TaskRepository(db),
        refresh_token_repository=RefreshTokenRepository(db),
    )

def get_task_service(request: Request, db: Session = Depends(get_db)) -> TaskService:
    return TaskService(
        user_repository=UserRepository(db),
        task_repository=TaskRepository(db),
    )