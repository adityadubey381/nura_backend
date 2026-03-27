import logging
import json
import asyncio
from datetime import datetime, timezone
from typing import Optional, Dict, Any, List
import redis.asyncio as aioredis
from fastapi.concurrency import run_in_threadpool
from tenacity import retry, stop_after_attempt, wait_exponential

from app.core.config import settings
from app.integrations import yahoo_finance
from app.utils.symbol_mapper import normalize_symbol

logger = logging.getLogger(__name__)

class MarketDataUnavailable(Exception):
    pass

# Initialize Redis client asynchronously. This prevents Redis network IO from blocking the event loop.
try:
    redis_client = aioredis.from_url(settings.REDIS_URL, decode_responses=True)
except Exception as e:
    logger.error(f"Failed to initialize async redis client: {e}")
    redis_client = None

def _get_timeout_price(symbol: str) -> Optional[float]:
    """Helper method to isolate the synchronous timeout logic if needed, but we will wrap the threadpool call with asyncio.wait_for"""
    return yahoo_finance.get_current_price(symbol)

@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=3))
async def _fetch_price_with_retry(symbol: str) -> float:
    """Fetch price from yahoo finance using threadpool with a forced timeout and retries."""
    # We use asyncio.wait_for on top of run_in_threadpool to enforce a 3s timeout
    price = await asyncio.wait_for(
        run_in_threadpool(yahoo_finance.get_current_price, symbol),
        timeout=3.0
    )
    if price is None:
         raise MarketDataUnavailable(f"Price for {symbol} returned None.")
    return price

async def get_market_data(symbol: str) -> Dict[str, Any]:
    """
    Fetch live stock price asynchronously using caching, fallback, and non-blocking external API calls.
    Returns: { "symbol": "AAPL.NS", "price": float | null, "timestamp": string | null, "error": string | null }
    """
    normalized_symbol = normalize_symbol(symbol)
    cache_key = f"stock:{normalized_symbol}"
    
    # Check cache first
    cached_data = None
    if redis_client:
        try:
            cached_data_str = await redis_client.get(cache_key)
            if cached_data_str:
                cached_data = json.loads(cached_data_str)
                logger.info(f"cache_hit: {normalized_symbol} from redis")
                return cached_data
            else:
                logger.info(f"cache_miss: {normalized_symbol} missing in redis")
        except Exception as e:
            logger.warning(f"Redis get failed for {normalized_symbol} (cache check missed): {e}")

    # Fallback to fetching logic if cache miss
    try:
        price = await _fetch_price_with_retry(normalized_symbol)
        logger.info(f"api_success: {normalized_symbol} fetched successfully from yfinance")
        
        response_data = {
            "symbol": normalized_symbol,
            "price": price,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "error": None
        }
        
        # Save to cache
        if redis_client:
            try:
                # Cache for 5 minutes (300 seconds)
                await redis_client.setex(cache_key, 300, json.dumps(response_data))
            except Exception as e:
                logger.warning(f"Redis set failed for {normalized_symbol}: {e}")
                
        return response_data
        
    except Exception as e:
        logger.error(f"api_failure: {normalized_symbol} failed to fetch from yfinance. Error: {str(e)}")
        # API totally failed (timeout + retries exhausted). Fallback.
        
        return {
            "symbol": normalized_symbol,
            "price": None,
            "timestamp": None,
            "error": "data unavailable"
        }

async def get_historical_data(symbol: str, period: str = "1mo", interval: str = "1d") -> List[Dict[str, Any]]:
    """
    Fetch historical data asynchronously wrapping blocking code.
    Since historical data isn't directly exposed in the requested prompt schema, this is a helper.
    """
    normalized_symbol = normalize_symbol(symbol)
    try:
        data = await asyncio.wait_for(
             run_in_threadpool(yahoo_finance.get_historical_data, normalized_symbol, period, interval),
             timeout=5.0
        )
        return data
    except Exception as e:
        logger.error(f"Error fetching historical data for {normalized_symbol}: {e}")
        return []
