from datetime import date
from decimal import Decimal

from app.application.dto import SaleCreateInput
from app.application.use_cases.auth import AuthenticateUser
from app.application.use_cases.sales import CreateSale
from app.domain.exceptions import UnauthorizedError
from app.infrastructure.persistence.repositories import (
    SqlAlchemyCatalogRepository,
    SqlAlchemySaleRepository,
    SqlAlchemyUserRepository,
)
from app.infrastructure.security.jwt import JwtTokenService
from app.infrastructure.security.password import BcryptPasswordHasher
import pytest


def test_authenticate_success(db_session):
    uc = AuthenticateUser(
        SqlAlchemyUserRepository(db_session),
        BcryptPasswordHasher(),
        JwtTokenService(),
    )
    result = uc.execute("admin", "demo1234")
    assert result.access_token
    assert result.full_name == "Tester"


def test_authenticate_failure(db_session):
    uc = AuthenticateUser(
        SqlAlchemyUserRepository(db_session),
        BcryptPasswordHasher(),
        JwtTokenService(),
    )
    with pytest.raises(UnauthorizedError):
        uc.execute("admin", "wrong")


def test_create_sale_ensures_catalog(db_session):
    catalogs = SqlAlchemyCatalogRepository(db_session)
    sales = SqlAlchemySaleRepository(db_session)
    uc = CreateSale(sales, catalogs)
    sale = uc.execute(
        SaleCreateInput(
            sold_at=date(2026, 7, 14),
            client_name="Cliente X",
            amount=Decimal("150.00"),
            seller="Novo Seller",
            channel="Novo Canal",
        ),
        user_id=1,
    )
    assert sale.id > 0
    assert "Novo Seller" in catalogs.list_names("seller")
    assert "Novo Canal" in catalogs.list_names("channel")
