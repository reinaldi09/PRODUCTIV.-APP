import uuid
from sqlalchemy import (
    Column, String, Integer, Date, DateTime, func,
    ForeignKey, Boolean, Numeric
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.database.db import Base


# =========================================================
# 1️⃣ PROFILE USER — data utama user dari Supabase
# =========================================================
class ProfileUser(Base):
    __tablename__ = "profile_user"

    # Internal UUID (opsional, tidak dipakai relasi)
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    # 🔐 Supabase Auth ID — digunakan untuk semua relasi
    supabase_user_id = Column(UUID(as_uuid=True), unique=True, nullable=False)
    email = Column(String, unique=True, nullable=False)

    # 🧍 Informasi profil tambahan
    name = Column(String, nullable=True)
    pekerjaan = Column(String, nullable=True)
    status = Column(String, nullable=True)  # e.g. "single", "married"
    waktu_luang_harian = Column(Integer, nullable=True)
    goals_utama = Column(String, nullable=True)
    description = Column(String, nullable=True)  # Additional description
    progress = Column(Integer, nullable=True, default=0)  # Progress percentage, e.g., 0-100
    target_date = Column(Date, nullable=True)  # Target date for goals
    goal_status = Column(String, nullable=True, default="not_started")  # Status of the goal: in_progress, completed, paused, etc.

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), server_default=func.now())

    # 🔗 Relasi antar tabel
    tasks = relationship("TaskUser", back_populates="profile", cascade="all, delete-orphan")
    updates = relationship("TaskProfileUpdate", back_populates="profile", cascade="all, delete-orphan")
    feedbacks = relationship("Feedback", back_populates="profile", cascade="all, delete-orphan")


# =========================================================
# 2️⃣ TASK USER — daftar task tiap user
# =========================================================
class TaskUser(Base):
    __tablename__ = "task_user"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    profile_id = Column(UUID(as_uuid=True), ForeignKey("profile_user.supabase_user_id"), nullable=False)

    task_name = Column(String, nullable=False)
    reason = Column(String, nullable=False)
    target = Column(Date, nullable=True)
    score = Column(Numeric(5,2), nullable=True)
    ai_reasoning = Column(String, nullable=True)
    status = Column(Boolean, nullable=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), server_default=func.now())

    # Relationship
    profile = relationship("ProfileUser", back_populates="tasks")

# =========================================================
# 4️⃣ TASK PROFILE UPDATE — rekomendasi AI untuk user
# =========================================================
class TaskProfileUpdate(Base):
    __tablename__ = "task_profile_update"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    profile_id = Column(UUID(as_uuid=True), ForeignKey("profile_user.supabase_user_id"), nullable=False)

    status = Column(String, nullable=False)
    recommended_priority_slots = Column(Integer, nullable=False)
    motivational_quote = Column(String, nullable=False)
    mental_problem = Column(String, nullable=False)
    mental_solution = Column(String, nullable=False)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), server_default=func.now())

    profile = relationship("ProfileUser", back_populates="updates")


# =========================================================
# 5️⃣ FEEDBACK — feedback user ke AI
# =========================================================
class Feedback(Base):
    __tablename__ = "task_feedback_ai"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    profile_id = Column(UUID(as_uuid=True), ForeignKey("profile_user.supabase_user_id"), nullable=False)
    feedback = Column(String, nullable=False)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), server_default=func.now())

    profile = relationship("ProfileUser", back_populates="feedbacks")