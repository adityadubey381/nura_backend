from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.api.deps import get_current_user
from app.models.user import User
from app.core.database import get_db
from app.services import portfolio_service, signal_service, ai_service
from pydantic import BaseModel
from typing import Dict, Any, List
import asyncio

class AIAnalysisResponse(BaseModel):
    summary: str
    risk_level: str
    insights: List[str]

router = APIRouter()

@router.post("/analyze", response_model=AIAnalysisResponse)
async def analyze_portfolio_ai(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Send portfolio and signals data to LLM and return human-readable insights.
    """
    # 1. Fetch user's portfolio analysis (blocking I/O offloaded to threadpool)
    portfolio_data = await asyncio.to_thread(
        portfolio_service.get_portfolio_analysis, db, current_user.id
    )
    
    # 2. Extract unique symbols to fetch signals
    symbols = set()
    for p in portfolio_data:
        for holding in p.holdings:
            symbols.add(holding.symbol)
            
    # 3. Generate signals for each symbol concurrently in threadpool
    async def fetch_signal_task(sym):
        try:
            res = await asyncio.to_thread(signal_service.generate_signals, sym)
            return sym, res
        except Exception:
            return sym, "Could not generate signal"
            
    if symbols:
        signal_results = await asyncio.gather(*(fetch_signal_task(sym) for sym in symbols))
        signals_data = dict(signal_results)
    else:
        signals_data = {}
            
    # 4. Request AI insights
    insight_dict = await ai_service.generate_portfolio_insight(
        portfolio_data=portfolio_data, 
        signals=signals_data
    )
    
    return AIAnalysisResponse(**insight_dict)
