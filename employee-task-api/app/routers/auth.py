from fastapi import APIRouter, Depends, Response, status

from app.core.dependencies import get_user_service
from app.schemas.user import LoginRequest, TokenResponse, RefreshRequest
from app.services.user_service import UserService

from app.core.security import create_access_token

router = APIRouter(prefix="/auth", tags=["Auth"])

@router.post("/login", response_model=TokenResponse)
def login(
    credentials: LoginRequest,
    service: UserService = Depends(get_user_service),
):
    user, refresh_token = service.login(credentials.model_dump())
    token = create_access_token(user.id)
    return {"access_token": token, "refresh_token": refresh_token}

@router.post("/refresh", response_model=TokenResponse)
def refresh(
    request: RefreshRequest,
    service: UserService = Depends(get_user_service)
):
    user, refresh_token = service.refresh(request.refresh_token)
    access_token = create_access_token(user.id)
    return {
        "access_token": access_token,
        "refresh_token": refresh_token
    }

@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(
    request: RefreshRequest,
    service: UserService = Depends(get_user_service)
):
    service.logout(request.refresh_token)

    return Response(status_code=status.HTTP_204_NO_CONTENT)