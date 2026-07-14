from __future__ import annotations

import csv
import io
import math
from datetime import datetime

from app.application.dto import SaleCreateInput, SaleFilter, SaleListResult, SaleUpdateInput
from app.application.ports.repositories import CatalogRepository, SaleRepository
from app.domain.entities import Sale
from app.domain.exceptions import NotFoundError, ValidationError
from app.domain.periods import normalize_range


class ListSales:
    def __init__(self, sales: SaleRepository, *, max_page_size: int = 100):
        self._sales = sales
        self._max_page_size = max_page_size

    def execute(self, filters: SaleFilter) -> SaleListResult:
        from_date, to_date = normalize_range(filters.from_date, filters.to_date)
        page = max(1, filters.page)
        page_size = min(self._max_page_size, max(1, filters.page_size))
        normalized = SaleFilter(
            from_date=from_date,
            to_date=to_date,
            seller=filters.seller,
            channel=filters.channel,
            q=filters.q,
            page=page,
            page_size=page_size,
        )
        items, total = self._sales.list(normalized)
        pages = max(1, math.ceil(total / page_size)) if total else 1
        return SaleListResult(
            items=items,
            total=total,
            page=page,
            page_size=page_size,
            pages=pages,
        )


class GetSale:
    def __init__(self, sales: SaleRepository):
        self._sales = sales

    def execute(self, sale_id: int) -> Sale:
        sale = self._sales.get(sale_id)
        if not sale:
            raise NotFoundError("Venda não encontrada")
        return sale


class CreateSale:
    def __init__(self, sales: SaleRepository, catalogs: CatalogRepository):
        self._sales = sales
        self._catalogs = catalogs

    def execute(self, payload: SaleCreateInput, *, user_id: int | None) -> Sale:
        seller = payload.seller.strip()
        channel = payload.channel.strip()
        client = payload.client_name.strip()
        if not seller or not channel or not client:
            raise ValidationError("Cliente, vendedor e canal são obrigatórios")
        if payload.amount <= 0:
            raise ValidationError("Valor deve ser maior que zero")

        self._catalogs.ensure("seller", seller)
        self._catalogs.ensure("channel", channel)

        now = datetime.utcnow()
        sale = Sale(
            id=0,
            sold_at=payload.sold_at,
            client_name=client,
            amount=payload.amount,
            seller=seller,
            channel=channel,
            notes=(payload.notes.strip() if payload.notes else None),
            created_at=now,
            updated_at=now,
            created_by_id=user_id,
        )
        return self._sales.create(sale)


class UpdateSale:
    def __init__(self, sales: SaleRepository, catalogs: CatalogRepository):
        self._sales = sales
        self._catalogs = catalogs

    def execute(self, sale_id: int, payload: SaleUpdateInput) -> Sale:
        sale = GetSale(self._sales).execute(sale_id)
        data = {k: getattr(payload, k) for k in payload.fields_set}

        if "seller" in data and data["seller"] is not None:
            data["seller"] = data["seller"].strip()
            if not data["seller"]:
                raise ValidationError("Vendedor inválido")
            self._catalogs.ensure("seller", data["seller"])
        if "channel" in data and data["channel"] is not None:
            data["channel"] = data["channel"].strip()
            if not data["channel"]:
                raise ValidationError("Canal inválido")
            self._catalogs.ensure("channel", data["channel"])
        if "client_name" in data and data["client_name"] is not None:
            data["client_name"] = data["client_name"].strip()
            if not data["client_name"]:
                raise ValidationError("Cliente inválido")
        if "notes" in data and isinstance(data["notes"], str):
            data["notes"] = data["notes"].strip() or None
        if "amount" in data and data["amount"] is not None and data["amount"] <= 0:
            raise ValidationError("Valor deve ser maior que zero")

        for key, value in data.items():
            setattr(sale, key, value)
        sale.updated_at = datetime.utcnow()
        return self._sales.update(sale)


class DeleteSale:
    def __init__(self, sales: SaleRepository):
        self._sales = sales

    def execute(self, sale_id: int) -> None:
        if not self._sales.delete(sale_id):
            raise NotFoundError("Venda não encontrada")


class ExportSalesCsv:
    def __init__(self, sales: SaleRepository):
        self._sales = sales

    def execute(self, filters: SaleFilter) -> str:
        from_date, to_date = normalize_range(filters.from_date, filters.to_date)
        rows = self._sales.list_for_export(
            SaleFilter(
                from_date=from_date,
                to_date=to_date,
                seller=filters.seller,
                channel=filters.channel,
                q=filters.q,
            )
        )
        buffer = io.StringIO()
        writer = csv.writer(buffer, delimiter=";")
        writer.writerow(["id", "data", "cliente", "valor", "vendedor", "canal", "observacoes"])
        for sale in rows:
            writer.writerow(
                [
                    sale.id,
                    sale.sold_at.isoformat(),
                    sale.client_name,
                    f"{sale.amount:.2f}".replace(".", ","),
                    sale.seller,
                    sale.channel,
                    sale.notes or "",
                ]
            )
        return buffer.getvalue()
