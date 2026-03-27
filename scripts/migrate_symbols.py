import sys
import os

# Put app directory in path so absolute imports work
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.core.database import SessionLocal, Base, engine
# All models must be imported together so SQLAlchemy can fully resolve relationships
from app.models import user as _user_model      # noqa: F401
from app.models import portfolio as _portfolio_model  # noqa: F401
from app.models import holding as _holding_model  # noqa: F401
from app.models import rule as _rule_model  # noqa: F401
from app.models.holding import Holding
from app.utils.symbol_mapper import normalize_symbol

def migrate():
    print("Starting legacy symbol migration...")
    db = SessionLocal()
    try:
        holdings = db.query(Holding).all()
        updated_count = 0
        for holding in holdings:
            normalized = normalize_symbol(holding.symbol)
            if normalized != holding.symbol:
                print(f"Mapping legacy symbol: {holding.symbol} -> {normalized}")
                holding.symbol = normalized
                updated_count += 1
                
        if updated_count > 0:
            db.commit()
            print(f"Migration completed. Updated {updated_count} holdings.")
        else:
            print("Migration completed. No holdings required updating.")
    except Exception as e:
        db.rollback()
        print(f"Error during migration: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    migrate()
