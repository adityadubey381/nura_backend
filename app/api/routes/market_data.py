from typing import Optional
from fastapi import APIRouter, Depends, Query, HTTPException
from app.api.deps import get_current_user
from app.models.user import User
from app.services import market_data_service
from pydantic import BaseModel, Field

router = APIRouter()

class MarketDataResponse(BaseModel):
    symbol: str
    price: Optional[float] = None
    timestamp: Optional[str] = None
    error: Optional[str] = None

@router.get("", response_model=MarketDataResponse)
async def get_market_data(
    symbol: str = Query(..., min_length=1, description="Stock symbol to fetch data for (e.g., AAPL)"), 
    current_user: User = Depends(get_current_user)
):
    """
    Fetch live stock price asynchronously using the stock symbol.
    Data is fetched from Yahoo Finance, handled non-blockingly, and cached in Redis.
    Never blocks the event loop.
    """
    symbol = symbol.strip().upper()
    if not symbol:
         raise HTTPException(status_code=400, detail="Symbol cannot be empty.")
         
    response_data = await market_data_service.get_market_data(symbol=symbol)
    
    return MarketDataResponse(**response_data)
