import pytest
from app.services.signal_service import calculate_rsi, calculate_sma
import pandas as pd

def test_rsi_calculation():
    # Simple series
    prices = pd.Series([10, 12, 11, 13, 15, 14, 16, 18, 17, 19, 21, 20, 22, 24, 23])
    rsi = calculate_rsi(prices, period=14)
    assert 50 < rsi < 100 # Uptrend
    
def test_sma_calculation():
    prices = pd.Series([10, 20, 30, 40, 50])
    sma = calculate_sma(prices, period=5)
    assert sma == 30.0

def test_rsi_fallback():
    prices = pd.Series([], dtype=float)
    rsi = calculate_rsi(prices)
    assert rsi == 50.0
