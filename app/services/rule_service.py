from sqlalchemy.orm import Session
from app.models.rule import Rule, AlertLog
from app.schemas.rule_schema import RuleCreate
from app.services import market_data_service
from app.models.holding import Holding
from app.models.portfolio import Portfolio
from app.core.database import SessionLocal
import asyncio
from loguru import logger

def create_rule(db: Session, rule_in: RuleCreate, user_id: int):
    db_rule = Rule(
        user_id=user_id,
        symbol=rule_in.symbol.upper(),
        target_profit_pct=rule_in.target_profit_pct,
        target_loss_pct=rule_in.target_loss_pct,
        is_active=rule_in.is_active
    )
    db.add(db_rule)
    db.commit()
    db.refresh(db_rule)
    return db_rule

def get_rules_by_user(db: Session, user_id: int):
    return db.query(Rule).filter(Rule.user_id == user_id).all()

def evaluate_rules_for_symbol(symbol: str):
    """
    Evaluates all active rules for a specific symbol to minimize queries and network calls.
    intended to be called individually for each symbol by Celery workers.
    """
    from sqlalchemy.orm import Session
    from sqlalchemy import func
    from app.core.database import SessionLocal
    from app.models.holding import Holding
    from app.models.portfolio import Portfolio
    
    db = SessionLocal()
    try:
        try:
            current_price = market_data_service.get_live_price(symbol)
        except market_data_service.MarketDataUnavailable:
            logger.warning(f"Skipping rule evaluation for {symbol}: price unavailable.")
            return

        active_rules = db.query(Rule).filter(Rule.symbol == symbol, Rule.is_active == True).all()
        if not active_rules:
            return

        # Pre-fetch all holding profiles for this symbol across all users to avoid N+1 queries
        holdings = db.query(
            Portfolio.user_id,
            func.sum(Holding.quantity).label('total_qty'),
            func.sum(Holding.quantity * Holding.buy_price).label('total_investment')
        ).join(Holding).filter(Holding.symbol == symbol).group_by(Portfolio.user_id).all()
        
        # Map by user_id
        holding_map = {row.user_id: row for row in holdings}

        for rule in active_rules:
            user_holding = holding_map.get(rule.user_id)
            if not user_holding or user_holding.total_qty == 0:
                continue
                
            avg_buy_price = user_holding.total_investment / user_holding.total_qty
            profit_loss_pct = ((current_price - avg_buy_price) / avg_buy_price) * 100.0
            
            triggered = False
            message = ""
            
            if rule.target_profit_pct is not None and profit_loss_pct >= rule.target_profit_pct:
                triggered = True
                message = f"Target Profit Hit! {rule.symbol} is up {profit_loss_pct:.2f}% (Target: {rule.target_profit_pct}%)"
                
            if rule.target_loss_pct is not None:
                loss_limit = abs(rule.target_loss_pct) * -1
                if profit_loss_pct <= loss_limit:
                    triggered = True
                    message = f"Stop Loss Hit! {rule.symbol} is down {profit_loss_pct:.2f}% (Limit: {loss_limit:.2f}%)"
                
            if triggered:
                try:
                    alert = AlertLog(rule_id=rule.id, message=message)
                    db.add(alert)
                    rule.is_active = False
                    db.commit()
                    logger.info(f"User {rule.user_id} Alert triggered: {message}")
                except Exception as e:
                    db.rollback()
                    logger.error(f"Failed to trigger rule {rule.id}: {e}")
                    
    except Exception as e:
        logger.error(f"Rule evaluation error for {symbol}: {e}")
    finally:
        db.close()
