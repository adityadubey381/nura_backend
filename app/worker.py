from app.celery_app import celery_app
from loguru import logger
from app.core.database import SessionLocal
from app.models.holding import Holding
from app.models.rule import Rule
from app.services.market_data_service import redis_client
from app.services.rule_service import evaluate_rules_for_symbol
import yfinance as yf

CACHE_EXPIRY = 300

@celery_app.task
def fetch_all_market_prices():
    """Background task scheduled every 1 min"""
    logger.info("Starting background market price fetch...")
    db = SessionLocal()
    try:
        holding_syms = db.query(Holding.symbol).distinct().all()
        rule_syms = db.query(Rule.symbol).filter(Rule.is_active == True).distinct().all()
        symbols = set(s[0] for s in holding_syms + rule_syms)
        
        if symbols and redis_client:
            sym_list = list(symbols)
            data = yf.download(sym_list, period="1d", group_by="ticker", timeout=10)
            
            pipeline = redis_client.pipeline()
            if len(sym_list) == 1:
                sym = sym_list[0]
                if not data.empty:
                    close_price = float(data['Close'].iloc[-1])
                    pipeline.setex(f"market_data:price:{sym}", CACHE_EXPIRY, close_price)
            else:
                for sym in sym_list:
                    try:
                        # Depending on yfinance version, 'Close' could be top-level or under ticker
                        if sym in data:
                            ticker_data = data[sym]
                            if not ticker_data.empty and not ticker_data['Close'].isna().all():
                                close_price = float(ticker_data['Close'].dropna().iloc[-1])
                                pipeline.setex(f"market_data:price:{sym}", CACHE_EXPIRY, close_price)
                    except Exception as e:
                        logger.error(f"Failed to parse yf data for {sym}: {e}")
            
            pipeline.execute()
            logger.info(f"Updated cache for {len(sym_list)} symbols.")
    except Exception as e:
        logger.error(f"Failed to fetch market prices in background: {e}")
    finally:
        db.close()

@celery_app.task
def dispatch_rule_evaluations():
    """Timer task: reads distinct symbols with active rules and shards them."""
    logger.info("Dispatching rule evaluations...")
    db = SessionLocal()
    try:
        symbols = db.query(Rule.symbol).filter(Rule.is_active == True).distinct().all()
        for (sym,) in symbols:
            evaluate_symbol_rules.delay(sym)
    finally:
        db.close()

@celery_app.task
def evaluate_symbol_rules(symbol: str):
    """Worker task: processes all rules for a specific symbol."""
    evaluate_rules_for_symbol(symbol)
