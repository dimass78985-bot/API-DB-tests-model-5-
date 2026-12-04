from sqlalchemy.orm import Session

from src.main.api.classes.api_manager import ApiManager
from src.main.api.models.account_credit_request import AccountCreditRequest
from src.main.api.db.crud.credit_crud import CreditCrudDb as Credit
from src.main.api.db.crud.account_crud import AccountCrudDb as Account
from src.main.api.db.crud.transaction_crud import TransactionCrudDb as Transaction
from src.main.api.models.create_account_response import CreateAccountResponse
from src.main.api.models.create_user_request import CreateUserRequestCredit
from src.main.api.models.create_user_request import CreateUserRequest


class TestUserCredit:
    def test_user_credit_valid(
            self, api_manager: ApiManager,
            create_credit_user_request: CreateUserRequestCredit, db_session: Session,
            create_user_account_for_credit: CreateAccountResponse):

        account_credit_request = AccountCreditRequest(
            accountId=create_user_account_for_credit.id,
            amount=5000,
            termMonths=12
        )
        response_credit = api_manager.user_steps.credit_valid(
            account_credit_request,
            create_credit_user_request
        )
        assert response_credit.amount == 5000, \
            "Сумма выданного кредита в ответе API должна быть равна 5000"
        assert create_user_account_for_credit.id == response_credit.id, \
            "ID счёта из ответа создания счёта не совпадает с ID счёта в ответе оформления кредита"

        credit_db = Credit.get_credit_by_credit_id(db_session, response_credit.creditId)
        account_db = Account.get_account_by_id(db_session, create_user_account_for_credit.id)

        assert credit_db is not None, \
            "Запись о кредите не найдена в БД"
        assert account_db is not None, \
            "Счёт пользователя не найден в БД"
        assert credit_db.balance == -5000, \
            "Баланс кредита в БД после оформления должен быть равен -5000"
        assert credit_db.account_id == create_user_account_for_credit.id, \
            "ID счёта в записи кредита в БД не совпадает с ID созданного счёта"
        assert credit_db.term_months == 12, \
            "Срок кредита в БД должен быть равен 12 месяцам"
        assert credit_db.id == response_credit.creditId, \
            "ID кредита в БД не совпадает с ID кредита в ответе API"
        assert account_db.balance == 5000, \
            "Баланс счёта в БД после оформления кредита должен быть равен 5000"

    def test_user_credit_invalid(
            self, api_manager: ApiManager, create_user_request: CreateUserRequest,
            db_session: Session, create_user_account: CreateAccountResponse):

        credit_db_before = Credit.get_credit_by_account_id(db_session, create_user_account.id)
        transaction_db_before = Transaction.get_transaction_by_account_id(db_session, create_user_account.id)

        assert credit_db_before is None, \
            "До оформления кредита запись о кредите не должна существовать"
        assert transaction_db_before is None, \
            "До оформления кредита запись о транзакции не должна существовать"

        account_credit_request = AccountCreditRequest(
            accountId=create_user_account.id,
            amount=5000,
            termMonths=12
        )
        api_manager.user_steps.credit_invalid(
            account_credit_request,
            create_user_request
        )
        response_info = api_manager.user_steps.get_transactions(
            create_user_account.id,
            create_user_request
        )

        assert response_info.balance == 0, \
            "Баланс счёта в ответе API не должен измениться после неуспешного оформления кредита"

        account_db_after = Account.get_account_by_id(db_session, create_user_account.id)
        transaction_db_after = Transaction.get_transaction_by_account_id(db_session, create_user_account.id)
        credit_db_after = Credit.get_credit_by_account_id(db_session, create_user_account.id)

        assert account_db_after is not None,\
            "Запись счёта должна существовать в БД"
        assert transaction_db_after is None, \
            "В БД не должна появиться запись о транзакции после неуспешного оформления кредита"
        assert credit_db_after is None, \
            "В БД не должна появиться запись о кредите после неуспешного оформления кредита"
        assert account_db_after.balance == 0, \
            "Баланс счёта в БД не должен измениться после неуспешного оформления кредита"
