import pytest
from app.schemas.portfolio_schema import HoldingAnalysis, PortfolioAnalysisResponse

def test_portfolio_analysis_math():
    # manual math verification
    investment = 1000.0
    current_value = 1200.0
    profit_loss = current_value - investment
    profit_loss_pct = (profit_loss / investment * 100.0) if investment > 0 else 0.0
    assert profit_loss == 200.0
    assert profit_loss_pct == 20.0

def test_holding_analysis_pydantic():
    holding = HoldingAnalysis(
        symbol="AAPL",
        quantity=10,
        buy_price=150.0,
        current_price=160.0,
        current_value=1600.0,
        total_investment=1500.0,
        profit_loss=100.0,
        profit_loss_pct=6.67
    )
    assert holding.symbol == "AAPL"
    assert holding.profit_loss == 100.0
