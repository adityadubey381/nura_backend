from pydantic import BaseModel, Field, field_validator
from typing import Optional, List
from datetime import datetime

class RuleBase(BaseModel):
    symbol: str = Field(..., min_length=1, max_length=10, pattern=r"^[A-Z0-9.\-]+$")
    target_profit_pct: Optional[float] = Field(None, gt=0)
    target_loss_pct: Optional[float] = Field(None, gt=0)
    is_active: bool = True

    @field_validator('symbol')
    @classmethod
    def format_symbol(cls, v: str):
        return v.strip().upper()

class RuleCreate(RuleBase):
    pass

class RuleResponse(RuleBase):
    id: int
    user_id: int

    model_config = {"from_attributes": True}

class AlertLogResponse(BaseModel):
    id: int
    rule_id: int
    message: str
    triggered_at: datetime

    model_config = {"from_attributes": True}
