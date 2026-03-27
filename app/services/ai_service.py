from openai import AsyncOpenAI
from app.core.config import settings
from fastapi import HTTPException, status
from pydantic import BaseModel, ValidationError
import json
from tenacity import retry, wait_random_exponential, stop_after_attempt, retry_if_exception_type
from loguru import logger

class AIInsightData(BaseModel):
    summary: str
    risk_level: str
    insights: list[str]

client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)

@retry(
    wait=wait_random_exponential(min=1, max=10),
    stop=stop_after_attempt(3),
    retry=retry_if_exception_type(Exception)
)
async def fetch_ai_completion(messages: list) -> str:
    response = await client.chat.completions.create(
        model="gpt-3.5-turbo-1106", # Ensure model supports JSON mode
        messages=messages,
        response_format={"type": "json_object"},
        temperature=0.7,
        max_tokens=600,
        timeout=15.0 # Timeout for reliability
    )
    return response.choices[0].message.content

async def generate_portfolio_insight(portfolio_data: list, signals: dict) -> dict:
    """
    Sends portfolio and signals data to OpenAI to generate structured insights.
    """
    if not settings.OPENAI_API_KEY or settings.OPENAI_API_KEY == "your_openai_api_key_here":
        return {
            "summary": "AI analysis is disabled.", 
            "risk_level": "UNKNOWN", 
            "insights": ["API Key not configured"]
        }
        
    system_prompt = (
        "You are a financial AI assistant. Provide structured human-readable insights in JSON format. "
        "Required keys: 'summary' (string), 'risk_level' (string), 'insights' (list of strings). "
        "CRITICAL: Do not provide financial advice or make trading decisions. Stay objective."
    )

    # Aggregate to save tokens
    aggregated_portfolio = []
    for p in portfolio_data:
        for h in p.holdings:
            aggregated_portfolio.append({
                "ticker": h.symbol,
                "val": round(h.current_value, 2),
                "pnl_%": round(h.profit_loss_pct, 2)
            })
    
    user_prompt = (
        f"Portfolio Data:\n{json.dumps(aggregated_portfolio)}\n\n"
        f"Recent Signals:\n{json.dumps(signals)}"
    )
    
    try:
        content = await fetch_ai_completion([
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ])
        
        # Parse and validate
        data = json.loads(content)
        validated_data = AIInsightData(**data)
        return validated_data.dict()
        
    except (json.JSONDecodeError, ValidationError) as e:
        logger.error(f"AI Response validation error: {e}")
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="AI generated invalid data format"
        )
    except Exception as e:
        logger.error(f"AI Service error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="AI Service currently unavailable"
        )
