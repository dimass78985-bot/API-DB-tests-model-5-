from src.main.api.db.models.transaction_table import Transaction
from sqlalchemy.orm import Session


class TransactionCrudDb:
    @staticmethod
    def get_transaction_by_credit_id(db: Session, creditID: int) -> Transaction | None:
        return db.query(Transaction).filter_by(credit_id=creditID).first()

    @staticmethod
    def get_transaction_by_account_id(db: Session, account_id: int) -> Transaction | None:
        return db.query(Transaction).filter_by(to_account_id=account_id).first()
