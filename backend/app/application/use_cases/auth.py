from __future__ import annotations

from app.application.dto import AuthResult
from app.application.ports.repositories import UserRepository
from app.application.ports.security import PasswordHasher, TokenService
from app.domain.entities import User
from app.domain.exceptions import UnauthorizedError


class AuthenticateUser:
    def __init__(
        self,
        users: UserRepository,
        passwords: PasswordHasher,
        tokens: TokenService,
    ):
        self._users = users
        self._passwords = passwords
        self._tokens = tokens

    def execute(self, username: str, password: str) -> AuthResult:
        user = self._users.get_by_username(username)
        if not user or not self._passwords.verify(password, user.hashed_password):
            raise UnauthorizedError("Usuário ou senha incorretos")
        return AuthResult(
            access_token=self._tokens.create(user.username),
            token_type="bearer",
            full_name=user.full_name,
        )


class GetCurrentUser:
    def __init__(self, users: UserRepository, tokens: TokenService):
        self._users = users
        self._tokens = tokens

    def execute(self, token: str) -> User:
        username = self._tokens.decode_subject(token)
        if not username:
            raise UnauthorizedError("Credenciais inválidas")
        user = self._users.get_by_username(username)
        if not user:
            raise UnauthorizedError("Credenciais inválidas")
        return user
