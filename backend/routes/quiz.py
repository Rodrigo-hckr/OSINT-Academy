from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from models.database import get_db
from middlewares.deps import require_student
from models.models import User
from schemas.schemas import QuestionOut, AttemptSubmit, AttemptOut
from controllers import quiz_controller

router = APIRouter()


@router.get("/{module_id}/questions", response_model=list[QuestionOut])
async def get_questions(
    module_id: str,
    user: User = Depends(require_student),
    db: AsyncSession = Depends(get_db),
):
    return await quiz_controller.get_questions(module_id, db)


@router.post("/{module_id}/submit", response_model=AttemptOut)
async def submit_attempt(
    module_id: str,
    payload: AttemptSubmit,
    user: User = Depends(require_student),
    db: AsyncSession = Depends(get_db),
):
    return await quiz_controller.submit_attempt(module_id, payload, user, db)
