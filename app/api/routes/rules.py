from fastapi import APIRouter, Depends
from typing import List
from sqlalchemy.orm import Session
from app.api.deps import get_current_user
from app.models.user import User
from app.services import rule_service
from app.schemas.rule_schema import RuleCreate, RuleResponse
from app.core.database import get_db

router = APIRouter()

@router.post("", response_model=RuleResponse)
def create_rule(
    rule_in: RuleCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Create a user-defined automation rule for target profit or stop loss.
    """
    return rule_service.create_rule(db=db, rule_in=rule_in, user_id=current_user.id)

@router.get("", response_model=List[RuleResponse])
def get_rules(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get all automation rules for the current user.
    """
    return rule_service.get_rules_by_user(db=db, user_id=current_user.id)
