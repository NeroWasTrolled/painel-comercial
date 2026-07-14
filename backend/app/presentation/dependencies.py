from functools import lru_cache

from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.application.use_cases.auth import AuthenticateUser, GetCurrentUser
from app.application.use_cases.catalogs import (
    CreateCatalogItem,
    DeactivateCatalogItem,
    ListCatalog,
    ListMetaOptions,
)
from app.application.use_cases.goals import GetGoal, UpdateGoal
from app.application.use_cases.metrics import ComputeMetrics
from app.application.use_cases.sales import (
    CreateSale,
    DeleteSale,
    ExportSalesCsv,
    GetSale,
    ListSales,
    UpdateSale,
)
from app.domain.entities import User
from app.infrastructure.config import settings
from app.infrastructure.database import get_db
from app.infrastructure.persistence.repositories import (
    SqlAlchemyCatalogRepository,
    SqlAlchemyGoalRepository,
    SqlAlchemySaleRepository,
    SqlAlchemyUserRepository,
)
from app.infrastructure.security.jwt import JwtTokenService
from app.infrastructure.security.password import BcryptPasswordHasher

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")


@lru_cache
def get_password_hasher() -> BcryptPasswordHasher:
    return BcryptPasswordHasher()


@lru_cache
def get_token_service() -> JwtTokenService:
    return JwtTokenService()


def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
) -> User:
    return GetCurrentUser(
        SqlAlchemyUserRepository(db),
        get_token_service(),
    ).execute(token)


def authenticate_user(db: Session = Depends(get_db)) -> AuthenticateUser:
    return AuthenticateUser(
        SqlAlchemyUserRepository(db),
        get_password_hasher(),
        get_token_service(),
    )


def list_meta_options(db: Session = Depends(get_db)) -> ListMetaOptions:
    return ListMetaOptions(SqlAlchemyCatalogRepository(db))


def list_catalog(db: Session = Depends(get_db)) -> ListCatalog:
    return ListCatalog(SqlAlchemyCatalogRepository(db))


def create_catalog_item(db: Session = Depends(get_db)) -> CreateCatalogItem:
    return CreateCatalogItem(SqlAlchemyCatalogRepository(db))


def deactivate_catalog_item(db: Session = Depends(get_db)) -> DeactivateCatalogItem:
    return DeactivateCatalogItem(SqlAlchemyCatalogRepository(db))


def list_sales_uc(db: Session = Depends(get_db)) -> ListSales:
    return ListSales(SqlAlchemySaleRepository(db), max_page_size=settings.max_page_size)


def get_sale_uc(db: Session = Depends(get_db)) -> GetSale:
    return GetSale(SqlAlchemySaleRepository(db))


def create_sale_uc(db: Session = Depends(get_db)) -> CreateSale:
    return CreateSale(SqlAlchemySaleRepository(db), SqlAlchemyCatalogRepository(db))


def update_sale_uc(db: Session = Depends(get_db)) -> UpdateSale:
    return UpdateSale(SqlAlchemySaleRepository(db), SqlAlchemyCatalogRepository(db))


def delete_sale_uc(db: Session = Depends(get_db)) -> DeleteSale:
    return DeleteSale(SqlAlchemySaleRepository(db))


def export_sales_uc(db: Session = Depends(get_db)) -> ExportSalesCsv:
    return ExportSalesCsv(SqlAlchemySaleRepository(db))


def get_goal_uc(db: Session = Depends(get_db)) -> GetGoal:
    return GetGoal(
        SqlAlchemyGoalRepository(db),
        default_weekly=settings.default_weekly_goal,
        default_monthly=settings.default_monthly_goal,
    )


def update_goal_uc(db: Session = Depends(get_db)) -> UpdateGoal:
    return UpdateGoal(
        SqlAlchemyGoalRepository(db),
        default_weekly=settings.default_weekly_goal,
        default_monthly=settings.default_monthly_goal,
    )


def compute_metrics_uc(db: Session = Depends(get_db)) -> ComputeMetrics:
    return ComputeMetrics(
        SqlAlchemySaleRepository(db),
        SqlAlchemyGoalRepository(db),
        default_weekly=settings.default_weekly_goal,
        default_monthly=settings.default_monthly_goal,
    )
