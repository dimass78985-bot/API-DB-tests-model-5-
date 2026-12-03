from sqlalchemy.orm import Session

from src.main.api.classes.api_manager import ApiManager
from src.main.api.models.account_credit_request import AccountCreditRequest
from src.main.api.db.crud.credit_crud import CreditCrudDb as Credit
from src.main.api.db.crud.account_crud import AccountCrudDb as Account
from src.main.api.db.crud.transaction_crud import TransactionCrudDb as Transaction
from src.main.api.models.create_user_request import CreateUserRequestCredit
from src.main.api.models.create_user_request import CreateUserRequest


class TestUserCredit:
    def test_user_credit_valid(
            self, api_manager: ApiManager,
            create_credit_user_request: CreateUserRequestCredit, db_session: Session):
        response_account = api_manager.user_steps.create_user_account(create_credit_user_request)

        assert response_account.balance == 0

        account_credit_request = AccountCreditRequest(
            accountId=response_account.id,
            amount=5000,
            termMonths=12
        )
        response_credit = api_manager.user_steps.credit_valid(
            account_credit_request,
            create_credit_user_request
        )
        assert response_credit.amount == 5000
        assert response_account.id == response_credit.id

        credit_db = Credit.get_credit_by_credit_id(db_session, response_credit.creditId)
        account_db = Account.get_account_by_id(db_session, response_account.id)

        assert credit_db.balance == -5000
        assert credit_db.account_id == response_account.id
        assert credit_db.term_months == 12
        assert credit_db.id == response_credit.creditId
        assert account_db.balance == 5000

    def test_user_credit_invalid(
            self, api_manager: ApiManager,
            create_user_request: CreateUserRequest, db_session: Session):
        response_account = api_manager.user_steps.create_user_account(create_user_request)

        assert response_account.balance == 0

        account_db_before = Account.get_account_by_id(db_session, response_account.id)
        transaction_db_before = Transaction.get_transaction(db_session, response_account.id)
        credit_db_before = Credit.get_credit_by_credit_id(db_session, response_account.id)

        assert account_db_before.balance == 0

        account_credit_request = AccountCreditRequest(
            accountId=response_account.id,
            amount=5000,
            termMonths=12
        )
        api_manager.user_steps.credit_invalid(
            account_credit_request,
            create_user_request
        )
        response_info = api_manager.user_steps.get_transactions(
            response_account.id,
            create_user_request
        )

        assert response_info.balance == 0

        account_db_after = Account.get_account_by_id(db_session, response_account.id)
        transaction_db_after = Transaction.get_transaction(db_session, response_account.id)
        credit_db_after = Credit.get_credit_by_credit_id(db_session, response_account.id)

        assert credit_db_before is None
        assert credit_db_after is None
        assert transaction_db_before is None
        assert transaction_db_after is None
        assert account_db_after.balance == 0
