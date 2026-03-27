from sqlalchemy.orm import Session, joinedload
from app.models.portfolio import Portfolio
from app.schemas.portfolio_schema import PortfolioCreate, PortfolioAnalysisResponse, HoldingAnalysis
from app.services import market_data_service

def get_portfolios_by_user(db: Session, user_id: int):
    return db.query(Portfolio).filter(Portfolio.user_id == user_id).all()

def create_portfolio(db: Session, portfolio_in: PortfolioCreate, user_id: int):
    db_portfolio = Portfolio(name=portfolio_in.name, user_id=user_id)
    db.add(db_portfolio)
    db.commit()
    db.refresh(db_portfolio)
    return db_portfolio

def get_portfolio_analysis(db: Session, user_id: int):
    # Fetch all portfolios for user, including holdings to avoid N+1 issues
    portfolios = db.query(Portfolio).options(joinedload(Portfolio.holdings)).filter(Portfolio.user_id == user_id).all()
    
    # Collect unique symbols to fetch price once per symbol, minimizing overhead
    symbols = {h.symbol for p in portfolios for h in p.holdings}
    live_prices = {}
    for sym in symbols:
        try:
            live_prices[sym] = market_data_service.get_live_price(sym)
        except market_data_service.MarketDataUnavailable:
            live_prices[sym] = None  # Neutral fallback placeholder

    analyses = []
    for p in portfolios:
        h_analyses = []
        p_total_investment = 0.0
        p_current_value = 0.0
        
        for h in p.holdings:
            investment = h.quantity * h.buy_price
            current_price = live_prices.get(h.symbol)
            if current_price is None:
                current_price = h.buy_price  # Neutrally hold value if price is offline
                
            current_value = h.quantity * current_price
            profit_loss = current_value - investment
            profit_loss_pct = (profit_loss / investment * 100.0) if investment > 0 else 0.0
            
            p_total_investment += investment
            p_current_value += current_value
            
            h_analyses.append(HoldingAnalysis(
                symbol=h.symbol,
                quantity=h.quantity,
                buy_price=h.buy_price,
                current_price=current_price,
                current_value=current_value,
                total_investment=investment,
                profit_loss=profit_loss,
                profit_loss_pct=profit_loss_pct
            ))
            
        p_profit_loss = p_current_value - p_total_investment
        p_profit_loss_pct = (p_profit_loss / p_total_investment * 100.0) if p_total_investment > 0 else 0.0
        
        analyses.append(PortfolioAnalysisResponse(
            portfolio_id=p.id,
            portfolio_name=p.name,
            total_investment=p_total_investment,
            current_value=p_current_value,
            profit_loss=p_profit_loss,
            profit_loss_pct=p_profit_loss_pct,
            holdings=h_analyses
        ))
        
    return analyses
