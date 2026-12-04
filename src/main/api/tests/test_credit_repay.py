from sqlalchemy.orm import Session
from src.main.api.classes.api_manager import ApiManager
from src.main.api.models.create_user_request import CreateUserRequestCredit
from src.main.api.models.credit_repay_request import CreditRepayRequest
from src.main.api.db.crud.account_crud import AccountCrudDb as Account
from src.main.api.db.crud.credit_crud import CreditCrudDb as Credit
from src.main.api.db.crud.transaction_crud import TransactionCrudDb as Transaction
from src.main.api.models.account_credit_response import AccountCreditResponse


class TestCreditRepay:
    def test_credit_repay_valid(
            self, api_manager: ApiManager,create_credit_user_request: CreateUserRequestCredit,
            db_session: Session, create_credit_for_repay: AccountCreditResponse):

        account_db_after = Account.get_account_by_id(db_session, create_credit_for_repay.id)

        assert account_db_after.balance == 5000, \
            'Баланс счета в БД должен быть равен 5000'

        credit_repay_request = CreditRepayRequest(
            creditId=create_credit_for_repay.creditId,
            accountId=create_credit_for_repay.id,
            amount=5000,
        )
        credit_repay_response = api_manager.user_steps.credit_repay_valid(
            credit_repay_request,
            create_credit_user_request
        )
        assert credit_repay_response.creditId == create_credit_for_repay.creditId, \
            "ID погашаемого кредита не совпадает с ID оформленного кредита"
        assert credit_repay_response.amountDeposited == 5000, \
            "Сумма погашения кредита в ответе API должна быть равна 5000"

        transaction_db = Transaction.get_transaction_by_credit_id(db_session, create_credit_for_repay.creditId)
        credit_db = Credit.get_credit_by_credit_id(db_session, create_credit_for_repay.creditId)
        account_db_after = Account.get_account_by_id(db_session, create_credit_for_repay.id)

        assert account_db_after.balance == 0, \
            "Баланс счета в БД не равен 0"
        assert credit_db.balance == 0, \
            'Остаток задолжности в БД после погашения не равен 0'
        assert transaction_db.transaction_type == 'credit_repayment', \
            'Тип транзакции в БД должен быть credit_repayment'

        credit_history_response = api_manager.user_steps.credit_history(create_credit_user_request)

        credit = credit_history_response.get_credit_by_id(create_credit_for_repay.creditId)
        assert credit.balance == 0, \
            'Остаток задолженности по кредиту в истории API после погашения должен быть равен 0'

    def test_credit_repay_invalid(
            self, api_manager: ApiManager,create_credit_user_request: CreateUserRequestCredit,
            db_session: Session, create_credit_for_repay: AccountCreditResponse):

        credit_repay_request = CreditRepayRequest(
            creditId=create_credit_for_repay.creditId,
            accountId=create_credit_for_repay.id,
            amount=5000,
        )
        credit_repay_response = api_manager.user_steps.credit_repay_valid(
            credit_repay_request,
            create_credit_user_request
        )
        assert credit_repay_response.creditId == create_credit_for_repay.creditId, \
            "ID погашаемого кредита в ответе API не совпадает с ID оформленного кредита"
        assert credit_repay_response.amountDeposited == 5000, \
            "Сумма погашения кредита в ответе API должна быть равна 5000"

        transaction_db = Transaction.get_transaction_by_account_id(db_session, create_credit_for_repay.id)
        credit_db = Credit.get_credit_by_credit_id(db_session, create_credit_for_repay.creditId)
        account_db_after = Account.get_account_by_id(db_session, create_credit_for_repay.id)

        assert account_db_after.balance == 0, \
            "Баланс счёта в БД после погашения кредита должен быть равен 0"
        assert credit_db.balance == 0, \
            "Остаток задолженности по кредиту в БД после погашения должен быть равен 0"
        assert transaction_db.to_account_id == credit_db.account_id, \
            "ID счёта получателя транзакции не совпадает с ID счёта кредита"

        api_manager.user_steps.credit_repay_invalid(
            credit_repay_request,
            create_credit_user_request
        )

        response_info_to = api_manager.user_steps.get_transactions(
            create_credit_for_repay.id,
            create_credit_user_request
        )

        assert response_info_to.balance == 0, \
            "Баланс счёта в ответе API после повторного погашения должен остаться равным 0"

        account_db_after = Account.get_account_by_id(db_session, create_credit_for_repay.id)

        assert account_db_after.balance == 0, \
            "Баланс счёта в БД после повторного погашения должен остаться равным 0"

        credit_history_response = api_manager.user_steps.credit_history(
            create_credit_user_request
        )

        credit = credit_history_response.get_credit_by_id(create_credit_for_repay.creditId)
        assert credit.balance == 0, \
            "Остаток задолженности по кредиту в истории API после погашения должен быть равен 0"
