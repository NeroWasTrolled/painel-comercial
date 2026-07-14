from fastapi import APIRouter, Depends

from app.application.dto import GoalUpdateInput
from app.application.use_cases.goals import GetGoal, UpdateGoal
from app.domain.entities import User
from app.presentation.dependencies import get_current_user, get_goal_uc, update_goal_uc
from app.presentation.schemas import GoalOut, GoalUpdate

router = APIRouter(prefix="/api/goals", tags=["goals"])


@router.get("", response_model=GoalOut)
def get_goal(
    _: User = Depends(get_current_user),
    use_case: GetGoal = Depends(get_goal_uc),
):
    return GoalOut.model_validate(use_case.execute())


@router.put("", response_model=GoalOut)
def update_goal(
    payload: GoalUpdate,
    _: User = Depends(get_current_user),
    use_case: UpdateGoal = Depends(update_goal_uc),
):
    goal = use_case.execute(GoalUpdateInput(**payload.model_dump(exclude_unset=True)))
    return GoalOut.model_validate(goal)
