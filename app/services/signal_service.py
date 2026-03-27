import pandas as pd
import yfinance as yf
from fastapi import HTTPException, status
from typing import Dict, Any

def calculate_sma(series: pd.Series, period: int = 14) -> float:
    if len(series) < period:
        return float(series.iloc[-1]) if not series.empty else 0.0
    val = series.rolling(window=period).mean().iloc[-1]
    return float(val) if not pd.isna(val) else 0.0

def calculate_rsi(series: pd.Series, period: int = 14) -> float:
    if len(series) < period:
        return 50.0  # Assumes neutral if not enough data
        
    delta = series.diff()
    
    # Simple Moving Average for RS
    gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
    
    rs = gain / loss
    rsi = 100 - (100 / (1 + rs))
    
    val = rsi.iloc[-1]
    if pd.isna(val):
        return 50.0
    return float(val)

def generate_signals(symbol: str) -> Dict[str, Any]:
    try:
        # Fetch historical data
        ticker = yf.Ticker(symbol.upper())
        data = ticker.history(period="1mo") # 1 month should be enough for 14 period RSI and SMA
        
        if data.empty:
            raise ValueError(f"No historical data found for {symbol}")
            
        close_prices = data['Close']
        
        current_price = float(close_prices.iloc[-1])
        rsi_14 = calculate_rsi(close_prices, 14)
        sma_14 = calculate_sma(close_prices, 14)
        
        # Determine signal based on RSI
        signal = "HOLD"
        if rsi_14 < 30:
            signal = "BUY"
        elif rsi_14 > 70:
            signal = "SELL"
            
        return {
            "symbol": symbol.upper(),
            "current_price": current_price,
            "rsi_14": round(rsi_14, 2),
            "sma_14": round(sma_14, 2),
            "signal": signal,
            "message": f"RSI is at {round(rsi_14, 2)}. Generated {signal} signal."
        }
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
