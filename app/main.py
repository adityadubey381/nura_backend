from fastapi import FastAPI
from contextlib import asynccontextmanager
import asyncio
from app.core.config import settings
from app.core.logging import setup_logging
from app.api.routes import auth, portfolio, holding, market_data, signals, rules, ai
from app.core.database import engine, Base
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware

# Make sure models are imported before creating tables
from app.models import user as user_model, portfolio as portfolio_model, holding as holding_model, rule as rule_model

# Setup structured logging
setup_logging()

# Initialize Rate Limiter
limiter = Limiter(key_func=get_remote_address, default_limits=["100/minute"])

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Background rule evaluation is now handled by Celery
    yield

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    lifespan=lifespan
)

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
app.add_middleware(SlowAPIMiddleware)

@app.get("/health")
def health_check():
    return {"status": "ok"}

app.include_router(auth.router, prefix="/api/v1/auth", tags=["auth"])
app.include_router(portfolio.router, prefix="/api/v1/portfolio", tags=["portfolio"])
app.include_router(holding.router, prefix="/api/v1/holding", tags=["holding"])
app.include_router(market_data.router, prefix="/api/v1/market-data", tags=["market-data"])
app.include_router(signals.router, prefix="/api/v1/signals", tags=["signals"])
app.include_router(rules.router, prefix="/api/v1/rules", tags=["rules"])
app.include_router(ai.router, prefix="/api/v1/ai", tags=["ai"])
