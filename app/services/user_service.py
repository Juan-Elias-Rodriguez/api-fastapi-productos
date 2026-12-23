"""Lógica de negocio de usuarios (sin nada de HTTP)."""
from sqlmodel import Session, select

from app.core.security import hash_password, verify_password
from app.models.user import User
from app.schemas.user import UserCreate


class UserAlreadyExistsError(Exception):
    """El username o el email ya están registrados."""


def get_by_username(session: Session, username: str) -> User | None:
    return session.exec(select(User).where(User.username == username)).first()


def create_user(session: Session, data: UserCreate) -> User:
    email = data.email.lower()
    exists = session.exec(
        select(User).where((User.username == data.username) | (User.email == email))
    ).first()
    if exists:
        raise UserAlreadyExistsError
    user = User(username=data.username, email=email, hashed_password=hash_password(data.password))
    session.add(user)
    session.commit()
    session.refresh(user)
    return user


def authenticate(session: Session, username: str, password: str) -> User | None:
    user = get_by_username(session, username)
    if user is None or not user.is_active or not verify_password(password, user.hashed_password):
        return None
    return user
