import logging
import yfinance as yf
from typing import List, Dict, Any, Optional

logger = logging.getLogger(__name__)

def get_current_price(symbol: str) -> Optional[float]:
    """
    Fetch the latest current price for a stock symbol synchronously from Yahoo Finance.
    Should be run in a threadpool to avoid event loop blocking.
    """
    try:
        ticker = yf.Ticker(symbol)
        # Fast extraction using 'fast_info' property if available, 
        # fallback to 'history' if fast_info doesn't have the current price
        try:
            # yfinance > 0.2.0 uses fast_info
            return float(ticker.fast_info['lastPrice'])
        except (AttributeError, KeyError):
            # Fallback for older versions or missing info
            history = ticker.history(period="1d")
            if not history.empty:
                return float(history['Close'].iloc[-1])
            return None
    except Exception as e:
        logger.error(f"Error fetching current price for {symbol} from yfinance: {e}")
        raise

def get_historical_data(symbol: str, period: str = "1mo", interval: str = "1d") -> List[Dict[str, Any]]:
    """
    Fetch historical data for a stock symbol synchronously from Yahoo Finance.
    Should be run in a threadpool.
    """
    try:
        ticker = yf.Ticker(symbol)
        history = ticker.history(period=period, interval=interval)
        
        if history.empty:
            return []
            
        data = []
        for index, row in history.iterrows():
            data.append({
                "date": index.strftime('%Y-%m-%d %H:%M:%S') if hasattr(index, 'strftime') else str(index),
                "open": float(row["Open"]),
                "high": float(row["High"]),
                "low": float(row["Low"]),
                "close": float(row["Close"]),
                "volume": int(row["Volume"])
            })
            
        return data
    except Exception as e:
        logger.error(f"Error fetching historical data for {symbol} from yfinance: {e}")
        raise
