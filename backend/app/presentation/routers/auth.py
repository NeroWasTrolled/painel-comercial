from fastapi import APIRouter, Depends

from app.application.use_cases.auth import AuthenticateUser
from app.presentation.dependencies import authenticate_user
from app.presentation.schemas import LoginRequest, Token

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/login", response_model=Token)
def login(
    payload: LoginRequest,
    use_case: AuthenticateUser = Depends(authenticate_user),
):
    result = use_case.execute(payload.username, payload.password)
    return Token(
        access_token=result.access_token,
        token_type=result.token_type,
        full_name=result.full_name,
    )
