import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy.orm import Session
from app.core.database import engine
from app.services import auth_service, portfolio_service
from app.schemas.user_schema import UserCreate
from app.schemas.portfolio_schema import PortfolioCreate

def seed():
    with Session(engine) as db:
        print("Seeding initial data...")
        user_in = UserCreate(email="admin@example.com", password="adminpassword")
        user = auth_service.get_user_by_email(db, email=user_in.email)
        if not user:
            user = auth_service.create_user(db, user_in=user_in)
            print(f"Created user: {user.email}")
        
        port_in = PortfolioCreate(name="Default Portfolio")
        port = portfolio_service.create_portfolio(db, portfolio_in=port_in, user_id=user.id)
        print(f"Created portfolio: {port.name} for user {user.email}")
        print("Seeding complete!")

if __name__ == "__main__":
    seed()
