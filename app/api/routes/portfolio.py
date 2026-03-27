from typing import List
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.api.deps import get_current_user
from app.services import portfolio_service
from app.schemas.portfolio_schema import PortfolioCreate, PortfolioResponse, PortfolioAnalysisResponse
from app.models.user import User

router = APIRouter()

@router.post("", response_model=PortfolioResponse)
def create_portfolio(
    portfolio_in: PortfolioCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return portfolio_service.create_portfolio(db=db, portfolio_in=portfolio_in, user_id=current_user.id)

@router.get("", response_model=List[PortfolioResponse])
def read_portfolios(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return portfolio_service.get_portfolios_by_user(db=db, user_id=current_user.id)

@router.get("/analysis", response_model=List[PortfolioAnalysisResponse])
def analyze_portfolios(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Get full analysis of all portfolios for the current user including real-time performance.
    """
    return portfolio_service.get_portfolio_analysis(db=db, user_id=current_user.id)
