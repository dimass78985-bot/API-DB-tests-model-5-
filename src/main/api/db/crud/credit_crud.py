from src.main.api.db.models.credit_table import Credit
from sqlalchemy.orm import Session


class CreditCrudDb:
    @staticmethod
    def get_credit_by_credit_id(db: Session, credit_id: int) -> Credit | None:
        account = db.query(Credit).filter_by(id=credit_id).first()

        if account:
            db.refresh(account)

        return account

    @staticmethod
    def get_credit_by_account_id(db: Session, account_id: int) -> Credit | None:
        account = db.query(Credit).filter_by(account_id=account_id).first()

        if account:
            db.refresh(account)

        return account
