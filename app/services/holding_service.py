from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from app.models.holding import Holding
from app.models.portfolio import Portfolio
from app.schemas.portfolio_schema import HoldingCreate
from app.utils.symbol_mapper import normalize_symbol
from app.services.market_data_service import get_market_data
import logging

logger = logging.getLogger(__name__)

async def create_holding(db: Session, holding_in: HoldingCreate, user_id: int):
    # Pass user input through symbol normalization boundary
    normalized_symbol = normalize_symbol(holding_in.symbol)
    
    # Reject index symbols from holdings unconditionally
    if normalized_symbol.startswith("^"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Index symbols (e.g. ^BSESN, ^NSEI) cannot be added to portfolio holdings"
        )
        
    # Verify portfolio exists and belongs to user
    portfolio = db.query(Portfolio).filter(
        Portfolio.id == holding_in.portfolio_id, 
        Portfolio.user_id == user_id
    ).first()
    
    if not portfolio:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="Portfolio not found or unauthorized"
        )
        
    # Fetch realtime price in background to supplement potential absence
    market_data = await get_market_data(normalized_symbol)
    real_time_price = market_data.get("price")
    
    # Determine ultimate buy price
    if holding_in.buy_price is not None:
        final_buy_price = holding_in.buy_price
    elif real_time_price is not None:
        final_buy_price = real_time_price
    else:
        # Default fallback to 0.0 with warning if user provided nothing AND API failed
        logger.warning(f"Could not fetch real-time price for {normalized_symbol}. Using fallback 0.0")
        final_buy_price = 0.0

    # Check if holding already exists exclusively under normalized_symbol
    db_holding = db.query(Holding).filter(
        Holding.portfolio_id == holding_in.portfolio_id,
        Holding.symbol == normalized_symbol
    ).first()
    
    if db_holding:
        # Update existing holding intelligently with average price
        total_value = (db_holding.quantity * db_holding.buy_price) + (holding_in.quantity * final_buy_price)
        db_holding.quantity += holding_in.quantity
        db_holding.buy_price = total_value / db_holding.quantity
    else:
        # Create new holding correctly identifying realtime fetched price
        db_holding = Holding(
            portfolio_id=holding_in.portfolio_id,
            symbol=normalized_symbol,
            quantity=holding_in.quantity,
            buy_price=final_buy_price
        )
        db.add(db_holding)
        
    db.commit()
    db.refresh(db_holding)
    return db_holding
