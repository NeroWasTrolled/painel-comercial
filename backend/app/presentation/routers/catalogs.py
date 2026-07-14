from fastapi import APIRouter, Depends

from app.application.use_cases.catalogs import (
    CreateCatalogItem,
    DeactivateCatalogItem,
    ListCatalog,
)
from app.domain.entities import User
from app.presentation.dependencies import (
    create_catalog_item,
    deactivate_catalog_item,
    get_current_user,
    list_catalog,
)
from app.presentation.schemas import CatalogCreate, CatalogItemOut

router = APIRouter(prefix="/api/catalogs", tags=["catalogs"])


@router.get("/{kind}", response_model=list[CatalogItemOut])
def list_items(
    kind: str,
    _: User = Depends(get_current_user),
    use_case: ListCatalog = Depends(list_catalog),
):
    return [
        CatalogItemOut(id=item.id, name=item.name, active=item.active)
        for item in use_case.execute(kind)
    ]


@router.post("/{kind}", response_model=CatalogItemOut, status_code=201)
def create_item(
    kind: str,
    payload: CatalogCreate,
    _: User = Depends(get_current_user),
    use_case: CreateCatalogItem = Depends(create_catalog_item),
):
    item = use_case.execute(kind, payload.name)
    return CatalogItemOut(id=item.id, name=item.name, active=item.active)


@router.delete("/{kind}/{item_id}", response_model=CatalogItemOut)
def deactivate_item(
    kind: str,
    item_id: int,
    _: User = Depends(get_current_user),
    use_case: DeactivateCatalogItem = Depends(deactivate_catalog_item),
):
    item = use_case.execute(kind, item_id)
    return CatalogItemOut(id=item.id, name=item.name, active=item.active)
