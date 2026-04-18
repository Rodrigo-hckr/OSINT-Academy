from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from fastapi import HTTPException

from models.models import (
    Question, QuizAttempt, AttemptAnswer,
    UserProgress, User, Module
)
from schemas.schemas import AttemptSubmit, AttemptOut


async def get_questions(module_id: str, db: AsyncSession) -> list[Question]:
    result = await db.execute(
        select(Question)
        .where(Question.module_id == module_id)
        .order_by(Question.id)
    )
    questions = result.scalars().all()
    if not questions:
        raise HTTPException(status_code=404, detail="No hay preguntas para este módulo")
    return questions


async def submit_attempt(
    module_id: str,
    payload: AttemptSubmit,
    user: User,
    db: AsyncSession,
) -> QuizAttempt:
    # Verificar que el módulo existe
    result = await db.execute(select(Module).where(Module.id == module_id))
    module = result.scalar_one_or_none()
    if not module:
        raise HTTPException(status_code=404, detail="Módulo no encontrado")

    # Calcular score y XP
    correct = sum(1 for a in payload.answers if a.is_correct)
    total   = len(payload.answers) or 1
    score   = round((correct / total) * 100, 2)

    # XP: base del módulo × porcentaje correcto, bonificado por velocidad
    avg_time = sum(a.time_spent_seconds for a in payload.answers) / total
    speed_bonus = max(0, int((90 - avg_time) / 10))
    xp_earned = int((module.xp_reward * score / 100) + speed_bonus)

    # Guardar intento
    attempt = QuizAttempt(
        user_id=user.id,
        module_id=module_id,
        score=score,
        xp_earned=xp_earned,
        completed_at=datetime.utcnow(),
    )
    db.add(attempt)
    await db.flush()

    for ans in payload.answers:
        db.add(AttemptAnswer(
            attempt_id=attempt.id,
            question_id=ans.question_id,
            selected_option_id=ans.selected_option_id,
            is_correct=ans.is_correct,
            time_spent_seconds=ans.time_spent_seconds,
        ))

    # Actualizar progreso del usuario
    prog_result = await db.execute(
        select(UserProgress).where(
            UserProgress.user_id == user.id,
            UserProgress.module_id == module_id,
        )
    )
    progress = prog_result.scalar_one_or_none()
    if not progress:
        progress = UserProgress(user_id=user.id, module_id=module_id)
        db.add(progress)

    progress.attempts += 1
    progress.last_attempt_at = datetime.utcnow()
    progress.best_score = max(progress.best_score, score)
    progress.percent_complete = min(100.0, progress.best_score)

    # Sumar XP al usuario
    user.xp += xp_earned

    await db.commit()
    await db.refresh(attempt)
    return attempt
