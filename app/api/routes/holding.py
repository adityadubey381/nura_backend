from typing import List
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.api.deps import get_current_user
from app.services import holding_service
from app.schemas.portfolio_schema import HoldingCreate, HoldingResponse
from app.models.user import User
from app.models.holding import Holding
from app.models.portfolio import Portfolio

router = APIRouter()

@router.post("/", response_model=HoldingResponse)
async def add_holding(
    holding_in: HoldingCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return await holding_service.create_holding(db=db, holding_in=holding_in, user_id=current_user.id)

@router.get("/", response_model=List[HoldingResponse])
def get_user_holdings(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Fetch all holdings for a specific user across all their portfolios.
    """
    holdings = db.query(Holding).join(Portfolio).filter(Portfolio.user_id == current_user.id).all()
    return holdings
