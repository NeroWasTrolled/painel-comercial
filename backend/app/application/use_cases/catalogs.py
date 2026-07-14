from __future__ import annotations

from app.application.dto import MetaOptionsResult
from app.application.ports.repositories import CatalogRepository
from app.domain.entities import CatalogItem
from app.domain.exceptions import ConflictError, NotFoundError, ValidationError


class ListMetaOptions:
    def __init__(self, catalogs: CatalogRepository):
        self._catalogs = catalogs

    def execute(self) -> MetaOptionsResult:
        return MetaOptionsResult(
            sellers=self._catalogs.list_names("seller"),
            channels=self._catalogs.list_names("channel"),
        )


class ListCatalog:
    def __init__(self, catalogs: CatalogRepository):
        self._catalogs = catalogs

    def execute(self, kind: str) -> list[CatalogItem]:
        self._assert_kind(kind)
        return self._catalogs.list_items(kind)

    @staticmethod
    def _assert_kind(kind: str) -> None:
        if kind not in {"seller", "channel"}:
            raise ValidationError("Tipo de catálogo inválido")


class CreateCatalogItem:
    def __init__(self, catalogs: CatalogRepository):
        self._catalogs = catalogs

    def execute(self, kind: str, name: str) -> CatalogItem:
        ListCatalog._assert_kind(kind)
        clean = (name or "").strip()
        if not clean:
            raise ValidationError("Nome é obrigatório")
        existing = {n.lower() for n in self._catalogs.list_names(kind, active_only=False)}
        if clean.lower() in existing:
            raise ConflictError("Já existe um item com este nome")
        return self._catalogs.create(kind, clean)


class DeactivateCatalogItem:
    def __init__(self, catalogs: CatalogRepository):
        self._catalogs = catalogs

    def execute(self, kind: str, item_id: int) -> CatalogItem:
        ListCatalog._assert_kind(kind)
        try:
            return self._catalogs.deactivate(kind, item_id)
        except LookupError as exc:
            raise NotFoundError("Item não encontrado") from exc
