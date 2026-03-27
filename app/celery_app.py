from celery import Celery
from app.core.config import settings

celery_app = Celery(
    "worker",
    broker=settings.REDIS_URL,
    backend=settings.REDIS_URL
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    # Configure beat schedule
    beat_schedule={
        "fetch-market-prices-every-minute": {
            "task": "app.worker.fetch_all_market_prices",
            "schedule": 60.0,
        },
        "dispatch-rule-evaluations-every-minute": {
            "task": "app.worker.dispatch_rule_evaluations",
            "schedule": 60.0,
        },
    },
)

# Import tasks here to ensure they are registered with the decorator
import app.worker  # noqa
