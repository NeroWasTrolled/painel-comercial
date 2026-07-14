from fastapi import APIRouter, Depends

from app.application.use_cases.catalogs import ListMetaOptions
from app.domain.entities import User
from app.presentation.dependencies import get_current_user, list_meta_options
from app.presentation.schemas import MetaOptions, UserMe

router = APIRouter(prefix="/api", tags=["meta"])


@router.get("/me", response_model=UserMe)
def me(user: User = Depends(get_current_user)):
    return UserMe(id=user.id, username=user.username, full_name=user.full_name)


@router.get("/meta/options", response_model=MetaOptions)
def meta_options(
    _: User = Depends(get_current_user),
    use_case: ListMetaOptions = Depends(list_meta_options),
):
    result = use_case.execute()
    return MetaOptions(sellers=result.sellers, channels=result.channels)
