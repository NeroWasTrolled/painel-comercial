from datetime import datetime, timedelta

from jose import JWTError, jwt

from app.infrastructure.config import settings


class JwtTokenService:
    def create(self, subject: str) -> str:
        expire = datetime.utcnow() + timedelta(minutes=settings.access_token_expire_minutes)
        return jwt.encode(
            {"sub": subject, "exp": expire},
            settings.secret_key,
            algorithm=settings.jwt_algorithm,
        )

    def decode_subject(self, token: str) -> str | None:
        try:
            payload = jwt.decode(
                token,
                settings.secret_key,
                algorithms=[settings.jwt_algorithm],
            )
            subject = payload.get("sub")
            return subject if isinstance(subject, str) and subject else None
        except JWTError:
            return None
