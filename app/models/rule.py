from sqlalchemy import Column, Integer, String, Float, ForeignKey, Boolean, DateTime
from sqlalchemy.orm import relationship
from app.core.database import Base
from datetime import datetime

class Rule(Base):
    __tablename__ = "rules"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True, nullable=False)
    symbol = Column(String, index=True, nullable=False)
    target_profit_pct = Column(Float, nullable=True)
    target_loss_pct = Column(Float, nullable=True)
    is_active = Column(Boolean, default=True)

    owner = relationship("User", back_populates="rules")
    logs = relationship("AlertLog", back_populates="rule", cascade="all, delete-orphan")

class AlertLog(Base):
    __tablename__ = "alert_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    rule_id = Column(Integer, ForeignKey("rules.id"), nullable=False)
    message = Column(String, nullable=False)
    triggered_at = Column(DateTime, default=datetime.utcnow)
    
    rule = relationship("Rule", back_populates="logs")
