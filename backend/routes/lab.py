from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from models.database import get_db
from middlewares.deps import require_student
from models.models import User
from schemas.schemas import LabCommandIn, LabResultOut
from services.sandbox import run_sandbox

router = APIRouter()


@router.post("/{module_id}/command", response_model=LabResultOut)
async def run_command(
    module_id: str,
    payload: LabCommandIn,
    user: User = Depends(require_student),
    db: AsyncSession = Depends(get_db),
):
    """
    Ejecuta un comando en el sandbox simulado.
    - No genera tráfico de red real.
    - No ejecuta código en el sistema operativo.
    - El input ya viene sanitizado por el schema Pydantic.
    """
    result = run_sandbox(payload)

    # Sumar XP al usuario si ganó algo
    if result.xp_earned > 0:
        user.xp += result.xp_earned
        await db.commit()

    return result
