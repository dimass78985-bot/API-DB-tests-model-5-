from sqlalchemy.orm import Session
from src.main.api.classes.api_manager import ApiManager
from src.main.api.models.create_user_request import CreateUserRequestCredit
from src.main.api.models.credit_repay_request import CreditRepayRequest
from src.main.api.models.account_credit_request import AccountCreditRequest
from src.main.api.models.account_deposit_request import AccountDepositRequest
from src.main.api.db.crud.account_crud import AccountCrudDb as Account
from src.main.api.db.crud.credit_crud import CreditCrudDb as Credit
from src.main.api.db.crud.transaction_crud import TransactionCrudDb as Transaction


class TestCreditRepay:
    def test_credit_repay_valid(
            self, api_manager: ApiManager,
            create_credit_user_request: CreateUserRequestCredit, db_session: Session):
        response_account = api_manager.user_steps.create_user_account(create_credit_user_request)

        assert response_account.balance == 0

        account_db_before = Account.get_account_by_id(db_session, response_account.id)

        assert account_db_before.balance == 0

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

        transaction_db = Transaction.get_transaction(db_session, response_account.id)
        credit_db = Credit.get_credit_by_credit_id(db_session, response_credit.creditId)
        account_db_after = Account.get_account_by_id(db_session, response_account.id)

        assert account_db_after.balance == 5000
        assert transaction_db.to_account_id == credit_db.account_id
        assert credit_db.balance == -5000
        assert credit_db.term_months == 12

        account_deposit_request = AccountDepositRequest(
            accountId=response_account.id, amount=6000)
        response = api_manager.user_steps.account_deposit_valid(
            account_deposit_request,
            create_credit_user_request
        )

        assert response.balance == 11000

        account_db_after = Account.get_account_by_id(db_session, response_account.id)

        assert account_db_after.balance == 11000

        credit_repay_request = CreditRepayRequest(
            creditId=response_credit.creditId,
            accountId=response_account.id,
            amount=5000,
        )
        credit_repay_response = api_manager.user_steps.credit_repay_valid(
            credit_repay_request,
            create_credit_user_request
        )
        assert credit_repay_response.creditId == response_credit.creditId
        assert credit_repay_response.amountDeposited == 5000

        transaction_db = Transaction.get_transaction(db_session, response_account.id)
        credit_db = Credit.get_credit_by_credit_id(db_session, response_credit.creditId)
        account_db_after = Account.get_account_by_id(db_session, response_account.id)

        assert account_db_after.balance == 6000
        assert credit_db.balance == 0
        assert transaction_db.to_account_id == credit_db.account_id

        credit_history_response = api_manager.user_steps.credit_history(
            create_credit_user_request
        )

        credit = credit_history_response.get_credit_by_id(response_credit.creditId)
        assert credit.balance == 0

    def test_credit_repay_invalid(
            self, api_manager: ApiManager,
            create_credit_user_request: CreateUserRequestCredit, db_session: Session):
        response_account = api_manager.user_steps.create_user_account(create_credit_user_request)

        assert response_account.balance == 0

        account_db_before = Account.get_account_by_id(db_session, response_account.id)

        assert account_db_before.balance == 0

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

        transaction_db = Transaction.get_transaction(db_session, response_account.id)
        credit_db = Credit.get_credit_by_credit_id(db_session, response_credit.creditId)
        account_db_after = Account.get_account_by_id(db_session, response_account.id)

        assert account_db_after.balance == 5000
        assert transaction_db.to_account_id == credit_db.account_id
        assert credit_db.balance == -5000
        assert credit_db.term_months == 12

        account_deposit_request = AccountDepositRequest(
            accountId=response_account.id, amount=6000)
        response = api_manager.user_steps.account_deposit_valid(
            account_deposit_request,
            create_credit_user_request
        )

        assert response.balance == 11000

        account_db_after = Account.get_account_by_id(db_session, response_account.id)

        assert account_db_after.balance == 11000

        credit_repay_request = CreditRepayRequest(
            creditId=response_credit.creditId,
            accountId=response_account.id,
            amount=5000,
        )
        credit_repay_response = api_manager.user_steps.credit_repay_valid(
            credit_repay_request,
            create_credit_user_request
        )
        assert credit_repay_response.creditId == response_credit.creditId
        assert credit_repay_response.amountDeposited == 5000

        transaction_db = Transaction.get_transaction(db_session, response_account.id)
        credit_db = Credit.get_credit_by_credit_id(db_session, response_credit.creditId)
        account_db_after = Account.get_account_by_id(db_session, response_account.id)

        assert account_db_after.balance == 6000
        assert credit_db.balance == 0
        assert transaction_db.to_account_id == credit_db.account_id

        api_manager.user_steps.credit_repay_invalid(
            credit_repay_request,
            create_credit_user_request
        )

        response_info_to = api_manager.user_steps.get_transactions(
            response_account.id,
            create_credit_user_request
        )

        assert response_info_to.balance == 6000

        account_db_after = Account.get_account_by_id(db_session, response_account.id)

        assert account_db_after.balance == 6000

        credit_history_response = api_manager.user_steps.credit_history(
            create_credit_user_request
        )

        credit = credit_history_response.get_credit_by_id(response_credit.creditId)
        assert credit.balance == 0
