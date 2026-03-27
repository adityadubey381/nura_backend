from pydantic import BaseModel, Field, field_validator
from typing import List, Optional

class HoldingBase(BaseModel):
    symbol: str = Field(..., min_length=1, max_length=15, pattern=r"^[A-Z0-9.\-\^]+$")
    quantity: float = Field(..., gt=0)
    buy_price: Optional[float] = Field(None, gt=0)

    @field_validator('symbol', mode='before')
    @classmethod
    def format_symbol(cls, v):
        if isinstance(v, str):
            return v.strip().upper()
        return v

class HoldingCreate(HoldingBase):
    portfolio_id: int

class HoldingResponse(HoldingBase):
    id: int
    portfolio_id: int

    model_config = {"from_attributes": True}

class PortfolioBase(BaseModel):
    name: str

class PortfolioCreate(PortfolioBase):
    pass

class PortfolioResponse(PortfolioBase):
    id: int
    user_id: int
    holdings: List[HoldingResponse] = []
    total_investment: float = 0.0

    model_config = {"from_attributes": True}

class HoldingAnalysis(BaseModel):
    symbol: str
    quantity: float
    buy_price: float
    current_price: float
    current_value: float
    total_investment: float
    profit_loss: float
    profit_loss_pct: float
    
class PortfolioAnalysisResponse(BaseModel):
    portfolio_id: int
    portfolio_name: str
    total_investment: float
    current_value: float
    profit_loss: float
    profit_loss_pct: float
    holdings: List[HoldingAnalysis]
