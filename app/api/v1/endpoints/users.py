from fastapi import APIRouter, HTTPException, status

from app.api.deps import CurrentUser, SessionDep
from app.schemas.user import UserCreate, UserResponse
from app.services import user_service

router = APIRouter()


@router.post(
    "/",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Registrar un usuario nuevo",
    responses={409: {"description": "El username o el email ya existen"}},
)
def register(user_in: UserCreate, session: SessionDep) -> UserResponse:
    try:
        user = user_service.create_user(session, user_in)
    except user_service.UserAlreadyExistsError:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="El usuario o el email ya existen")
    return UserResponse.model_validate(user)


@router.get(
    "/me",
    response_model=UserResponse,
    summary="Datos del usuario autenticado (endpoint protegido)",
    responses={401: {"description": "Falta el token o es inválido/expirado"}},
)
def read_me(current_user: CurrentUser) -> UserResponse:
    return UserResponse.model_validate(current_user)
