from pydantic import BaseModel, EmailStr, field_validator
from typing import Optional
from datetime import datetime
import re


# ── Auth ──────────────────────────────────────────────────────────────

class LoginRequest(BaseModel):
    email: EmailStr
    password: str

    @field_validator("password")
    @classmethod
    def validate_password(cls, v: str) -> str:
        if len(v) < 8 or len(v) > 128:
            raise ValueError("Contraseña inválida")
        return v


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: "UserOut"


class UserOut(BaseModel):
    id: str
    email: str
    username: str
    role: str
    xp: int
    streak: int
    created_at: datetime

    class Config:
        from_attributes = True


# ── Modules ───────────────────────────────────────────────────────────

class ModuleOut(BaseModel):
    id: str
    slug: str
    title: str
    description: str
    difficulty: str
    xp_reward: int
    required_role: str
    order: int
    is_published: bool

    class Config:
        from_attributes = True


class ProgressOut(BaseModel):
    user_id: str
    module_id: str
    percent_complete: float
    best_score: float
    attempts: int
    last_attempt_at: Optional[datetime]

    class Config:
        from_attributes = True


# ── Quiz ──────────────────────────────────────────────────────────────

class OptionOut(BaseModel):
    id: str
    text: str
    is_correct: bool
    explanation: str

    class Config:
        from_attributes = True


class QuestionOut(BaseModel):
    id: str
    module_id: str
    text: str
    category: str
    code_snippet: Optional[str]
    difficulty: str
    xp_reward: int
    options: list[OptionOut]

    class Config:
        from_attributes = True


class AnswerIn(BaseModel):
    question_id: str
    selected_option_id: str
    is_correct: bool
    time_spent_seconds: int

    @field_validator("time_spent_seconds")
    @classmethod
    def clamp_time(cls, v: int) -> int:
        return max(0, min(v, 300))


class AttemptSubmit(BaseModel):
    answers: list[AnswerIn]


class AttemptOut(BaseModel):
    id: str
    user_id: str
    module_id: str
    score: float
    xp_earned: int
    completed_at: datetime

    class Config:
        from_attributes = True


# ── Lab ───────────────────────────────────────────────────────────────

class LabCommandIn(BaseModel):
    command: str
    args: list[str]
    timestamp: str

    @field_validator("command")
    @classmethod
    def sanitize_command(cls, v: str) -> str:
        # Solo letras minúsculas — sin operadores de shell
        if not re.match(r'^[a-z]{1,20}$', v):
            raise ValueError("Comando inválido")
        return v

    @field_validator("args", mode="before")
    @classmethod
    def sanitize_args(cls, v: list) -> list:
        clean = []
        for a in v[:5]:  # máximo 5 argumentos
            safe = re.sub(r'[;&|`$<>\\\'"()]', '', str(a))[:128]
            clean.append(safe)
        return clean


class LabResultOut(BaseModel):
    output: list[str]
    xp_earned: int
    objectives_completed: list[str]
    is_error: bool


# ── Leaderboard ───────────────────────────────────────────────────────

class LeaderboardEntry(BaseModel):
    rank: int
    user_id: str
    username: str
    xp: int
    role: str
    badge_count: int


class LeaderboardOut(BaseModel):
    items: list[LeaderboardEntry]
    total: int
    page: int
    size: int
    pages: int
