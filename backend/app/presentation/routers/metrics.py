from datetime import date

from fastapi import APIRouter, Depends, Query

from app.application.use_cases.metrics import ComputeMetrics
from app.domain.entities import User
from app.presentation.dependencies import compute_metrics_uc, get_current_user
from app.presentation.schemas import MetricsOut

router = APIRouter(prefix="/api/metrics", tags=["metrics"])


@router.get("", response_model=MetricsOut)
def get_metrics(
    from_date: date = Query(..., alias="from"),
    to_date: date = Query(..., alias="to"),
    _: User = Depends(get_current_user),
    use_case: ComputeMetrics = Depends(compute_metrics_uc),
):
    result = use_case.execute(from_date, to_date)
    return MetricsOut.model_validate(result)
