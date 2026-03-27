from fastapi import APIRouter, Depends
from app.api.deps import get_current_user
from app.models.user import User
from app.services import signal_service
from pydantic import BaseModel

class SignalResponse(BaseModel):
    symbol: str
    current_price: float
    rsi_14: float
    sma_14: float
    signal: str
    message: str

router = APIRouter()

@router.get("", response_model=SignalResponse)
def get_signal(
    symbol: str, 
    current_user: User = Depends(get_current_user)
):
    """
    Generate basic trading signals: Buy, Sell, Hold based on RSI < 30 or RSI > 70.
    """
    result = signal_service.generate_signals(symbol=symbol)
    return SignalResponse(**result)
