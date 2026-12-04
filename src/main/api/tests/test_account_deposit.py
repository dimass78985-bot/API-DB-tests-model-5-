from sqlalchemy.orm import Session

from src.main.api.classes.api_manager import ApiManager
from src.main.api.models.account_deposit_request import AccountDepositRequest
from src.main.api.db.crud.account_crud import AccountCrudDb as Account
from src.main.api.models.create_user_request import CreateUserRequest


class TestAccountDeposit:
    def test_account_deposit_valid(
            self, api_manager: ApiManager,
            create_user_request: CreateUserRequest, db_session: Session):

        response_account = api_manager.user_steps.create_user_account(create_user_request)
        assert response_account.balance == 0, "Баланс счета должен быть равен 0"

        account_from_db_before = Account.get_account_by_id(db_session, response_account.id)
        assert account_from_db_before.balance == 0, "Баланс счета в БД должен быть равен 0"

        account_deposit_request = AccountDepositRequest(
            accountId=response_account.id, amount=1200)
        response_deposit = api_manager.user_steps.account_deposit_valid(
            account_deposit_request,
            create_user_request
        )
        assert response_deposit.balance == 1200, "Баланс после пополнения должен быть равен 1200"

        account_from_db_after = Account.get_account_by_id(db_session, response_account.id)
        assert account_from_db_after.balance == 1200, "Баланс после пополнеия в БД должен быть равен 1200"

    def test_user_deposit_invalid(
            self, api_manager: ApiManager,
            create_user_request: CreateUserRequest, db_session: Session):

        response_account = api_manager.user_steps.create_user_account(create_user_request)
        assert response_account.balance == 0, "Баланс счета должен быть равен 0"

        account_deposit_request = AccountDepositRequest(
            accountId=response_account.id, amount=999)
        api_manager.user_steps.account_deposit_invalid(
            account_deposit_request,
            create_user_request
        )
        response_get_account_info = api_manager.user_steps.get_transactions(
            response_account.id,
            create_user_request
        )

        assert response_get_account_info.balance == 0, "Баланс счета после неуспешного пополнения должен быть равен 0"

        account_from_db = Account.get_account_by_id(db_session, response_account.id)
        assert account_from_db.balance == 0 , "Баланс счета после неуспешного пополнения в БД должен быть равен 0"

