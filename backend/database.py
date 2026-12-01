import datetime
from sqlalchemy import (
    create_engine, Column, Integer, String, Float, Boolean, DateTime, Text, JSON
)
from sqlalchemy.orm import declarative_base, sessionmaker
from backend.config import settings

engine = create_engine(
    settings.DATABASE_URL,
    connect_args={"check_same_thread": False} if settings.DATABASE_URL.startswith("sqlite") else {}
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class ConversationHistory(Base):
    __tablename__ = "conversation_history"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(String(64), index=True, default="default")
    role = Column(String(20), nullable=False) # user, assistant, system, tool
    content = Column(Text, nullable=False)
    tool_calls = Column(JSON, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

class SystemMetricHistory(Base):
    __tablename__ = "system_metric_history"

    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime, default=datetime.datetime.utcnow, index=True)
    cpu_percent = Column(Float, nullable=False)
    memory_percent = Column(Float, nullable=False)
    disk_percent = Column(Float, nullable=False)
    net_sent_mb = Column(Float, nullable=False, default=0.0)
    net_recv_mb = Column(Float, nullable=False, default=0.0)
    process_count = Column(Integer, nullable=False, default=0)

class SecurityAlert(Base):
    __tablename__ = "security_alerts"

    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime, default=datetime.datetime.utcnow, index=True)
    severity = Column(String(20), nullable=False) # low, medium, high, critical
    alert_type = Column(String(50), nullable=False)
    message = Column(Text, nullable=False)
    details = Column(JSON, nullable=True)
    acknowledged = Column(Boolean, default=False)

class AutomationTask(Base):
    __tablename__ = "automation_tasks"

    id = Column(String(64), primary_key=True, index=True)
    goal = Column(Text, nullable=False)
    plan = Column(JSON, nullable=True) # list of planned steps
    status = Column(String(30), default="pending") # pending, planning, waiting_confirmation, running, completed, failed, cancelled
    current_step = Column(Integer, default=0)
    total_steps = Column(Integer, default=0)
    results = Column(JSON, nullable=True)
    error_message = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    completed_at = Column(DateTime, nullable=True)

class Reminder(Base):
    __tablename__ = "reminders"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)
    due_time = Column(DateTime, nullable=False)
    is_completed = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

class FileAuditLog(Base):
    __tablename__ = "file_audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime, default=datetime.datetime.utcnow, index=True)
    operation = Column(String(50), nullable=False) # create, delete, move, copy, search
    source_path = Column(Text, nullable=False)
    target_path = Column(Text, nullable=True)
    status = Column(String(20), nullable=False) # success, failed, denied
    details = Column(Text, nullable=True)

class MLPredictionLog(Base):
    __tablename__ = "ml_prediction_logs"

    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime, default=datetime.datetime.utcnow, index=True)
    target_metric = Column(String(50), nullable=False) # cpu_next_minute, memory_next_minute, workload_class
    predicted_value = Column(Float, nullable=True)
    predicted_label = Column(String(50), nullable=True)
    actual_value = Column(Float, nullable=True)
    model_name = Column(String(100), nullable=False)

class UserSetting(Base):
    __tablename__ = "user_settings"

    id = Column(Integer, primary_key=True, index=True)
    key = Column(String(100), unique=True, index=True, nullable=False)
    value = Column(Text, nullable=False)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

def init_db():
    Base.metadata.create_all(bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

