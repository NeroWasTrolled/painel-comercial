from datetime import date

from fastapi import APIRouter, Depends, Query
from fastapi.responses import Response

from app.application.dto import SaleCreateInput, SaleFilter, SaleUpdateInput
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
from app.presentation.dependencies import (
    create_sale_uc,
    delete_sale_uc,
    export_sales_uc,
    get_current_user,
    get_sale_uc,
    list_sales_uc,
    update_sale_uc,
)
from app.presentation.schemas import SaleCreate, SaleListOut, SaleOut, SaleUpdate

router = APIRouter(prefix="/api/sales", tags=["sales"])


@router.get("", response_model=SaleListOut)
def list_sales(
    from_date: date = Query(..., alias="from"),
    to_date: date = Query(..., alias="to"),
    seller: str | None = None,
    channel: str | None = None,
    q: str | None = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(settings.default_page_size, ge=1, le=settings.max_page_size),
    _: User = Depends(get_current_user),
    use_case: ListSales = Depends(list_sales_uc),
):
    result = use_case.execute(
        SaleFilter(
            from_date=from_date,
            to_date=to_date,
            seller=seller,
            channel=channel,
            q=q,
            page=page,
            page_size=page_size,
        )
    )
    return SaleListOut(
        items=[SaleOut.model_validate(item) for item in result.items],
        total=result.total,
        page=result.page,
        page_size=result.page_size,
        pages=result.pages,
    )


@router.get("/export")
def export_sales(
    from_date: date = Query(..., alias="from"),
    to_date: date = Query(..., alias="to"),
    seller: str | None = None,
    channel: str | None = None,
    q: str | None = None,
    _: User = Depends(get_current_user),
    use_case: ExportSalesCsv = Depends(export_sales_uc),
):
    content = use_case.execute(
        SaleFilter(
            from_date=from_date,
            to_date=to_date,
            seller=seller,
            channel=channel,
            q=q,
        )
    )
    filename = f"vendas_{from_date.isoformat()}_{to_date.isoformat()}.csv"
    payload = "\ufeff" + content
    return Response(
        content=payload.encode("utf-8"),
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@router.post("", response_model=SaleOut, status_code=201)
def create_sale(
    payload: SaleCreate,
    user: User = Depends(get_current_user),
    use_case: CreateSale = Depends(create_sale_uc),
):
    sale = use_case.execute(
        SaleCreateInput(**payload.model_dump()),
        user_id=user.id,
    )
    return SaleOut.model_validate(sale)


@router.get("/{sale_id}", response_model=SaleOut)
def get_sale(
    sale_id: int,
    _: User = Depends(get_current_user),
    use_case: GetSale = Depends(get_sale_uc),
):
    return SaleOut.model_validate(use_case.execute(sale_id))


@router.put("/{sale_id}", response_model=SaleOut)
def update_sale(
    sale_id: int,
    payload: SaleUpdate,
    _: User = Depends(get_current_user),
    use_case: UpdateSale = Depends(update_sale_uc),
):
    data = payload.model_dump(exclude_unset=True)
    sale = use_case.execute(
        sale_id,
        SaleUpdateInput(**data, fields_set=frozenset(data.keys())),
    )
    return SaleOut.model_validate(sale)


@router.delete("/{sale_id}", status_code=204)
def delete_sale(
    sale_id: int,
    _: User = Depends(get_current_user),
    use_case: DeleteSale = Depends(delete_sale_uc),
):
    use_case.execute(sale_id)
    return Response(status_code=204)
