from app.core.database import SessionLocal
from sqlalchemy import text

def add_buy_price_column():
    db = SessionLocal()
    try:
        # Check if the column exists
        result = db.execute(text("SELECT column_name FROM information_schema.columns WHERE table_name='holdings' AND column_name='buy_price'"))
        if not result.fetchone():
            print("Adding buy_price column to holdings table...")
            db.execute(text("ALTER TABLE holdings ADD COLUMN buy_price FLOAT NOT NULL DEFAULT 0.0;"))
            db.commit()
            print("Column added successfully.")
        else:
            print("Column buy_price already exists.")
    except Exception as e:
        print(f"Error: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    add_buy_price_column()
