from datetime import datetime
from sqlalchemy import (
    Column, String, Integer, Boolean, DateTime,
    ForeignKey, Float, Enum, Text
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import DeclarativeBase, relationship
import uuid
import enum


class Base(DeclarativeBase):
    pass


class Role(str, enum.Enum):
    admin   = "admin"
    student = "student"
    guest   = "guest"


class Difficulty(str, enum.Enum):
    beginner     = "beginner"
    intermediate = "intermediate"
    advanced     = "advanced"


def gen_uuid():
    return str(uuid.uuid4())


class User(Base):
    __tablename__ = "users"

    id         = Column(String, primary_key=True, default=gen_uuid)
    email      = Column(String(254), unique=True, nullable=False, index=True)
    username   = Column(String(50),  unique=True, nullable=False)
    hashed_pw  = Column(String(128), nullable=False)
    role       = Column(Enum(Role), default=Role.student, nullable=False)
    xp         = Column(Integer, default=0, nullable=False)
    streak     = Column(Integer, default=0, nullable=False)
    is_active  = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    attempts   = relationship("QuizAttempt", back_populates="user")
    progress   = relationship("UserProgress",  back_populates="user")


class Module(Base):
    __tablename__ = "modules"

    id            = Column(String, primary_key=True, default=gen_uuid)
    slug          = Column(String(80), unique=True, nullable=False)
    title         = Column(String(120), nullable=False)
    description   = Column(Text, nullable=False)
    difficulty    = Column(Enum(Difficulty), nullable=False)
    xp_reward     = Column(Integer, default=100)
    required_role = Column(Enum(Role), default=Role.student)
    order         = Column(Integer, default=0)
    is_published  = Column(Boolean, default=False)

    questions = relationship("Question", back_populates="module")


class Question(Base):
    __tablename__ = "questions"

    id            = Column(String, primary_key=True, default=gen_uuid)
    module_id     = Column(String, ForeignKey("modules.id"), nullable=False)
    text          = Column(Text, nullable=False)
    category      = Column(String(80), nullable=False)
    code_snippet  = Column(Text, nullable=True)
    difficulty    = Column(String(20), default="medium")
    xp_reward     = Column(Integer, default=15)

    module  = relationship("Module", back_populates="questions")
    options = relationship("QuestionOption", back_populates="question", cascade="all, delete-orphan")


class QuestionOption(Base):
    __tablename__ = "question_options"

    id          = Column(String, primary_key=True, default=gen_uuid)
    question_id = Column(String, ForeignKey("questions.id"), nullable=False)
    text        = Column(Text, nullable=False)
    is_correct  = Column(Boolean, default=False, nullable=False)
    explanation = Column(Text, nullable=False)

    question = relationship("Question", back_populates="options")


class QuizAttempt(Base):
    __tablename__ = "quiz_attempts"

    id           = Column(String, primary_key=True, default=gen_uuid)
    user_id      = Column(String, ForeignKey("users.id"), nullable=False)
    module_id    = Column(String, ForeignKey("modules.id"), nullable=False)
    score        = Column(Float, default=0)
    xp_earned    = Column(Integer, default=0)
    completed_at = Column(DateTime, default=datetime.utcnow)

    user    = relationship("User", back_populates="attempts")
    answers = relationship("AttemptAnswer", back_populates="attempt", cascade="all, delete-orphan")


class AttemptAnswer(Base):
    __tablename__ = "attempt_answers"

    id                 = Column(String, primary_key=True, default=gen_uuid)
    attempt_id         = Column(String, ForeignKey("quiz_attempts.id"), nullable=False)
    question_id        = Column(String, ForeignKey("questions.id"), nullable=False)
    selected_option_id = Column(String, ForeignKey("question_options.id"), nullable=False)
    is_correct         = Column(Boolean, nullable=False)
    time_spent_seconds = Column(Integer, default=0)

    attempt = relationship("QuizAttempt", back_populates="answers")


class UserProgress(Base):
    __tablename__ = "user_progress"

    id               = Column(String, primary_key=True, default=gen_uuid)
    user_id          = Column(String, ForeignKey("users.id"), nullable=False)
    module_id        = Column(String, ForeignKey("modules.id"), nullable=False)
    percent_complete = Column(Float, default=0)
    best_score       = Column(Float, default=0)
    attempts         = Column(Integer, default=0)
    last_attempt_at  = Column(DateTime, nullable=True)

    user = relationship("User", back_populates="progress")


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id         = Column(String, primary_key=True, default=gen_uuid)
    user_id    = Column(String, nullable=True)   # null para acciones anónimas
    action     = Column(String(120), nullable=False)
    ip_hash    = Column(String(64), nullable=True)  # hash de IP, no la IP real
    created_at = Column(DateTime, default=datetime.utcnow)
    # Sin datos sensibles — solo acción y contexto mínimo
