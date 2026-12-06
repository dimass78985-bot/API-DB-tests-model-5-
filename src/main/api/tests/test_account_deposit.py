from sqlalchemy.orm import Session


from src.main.api.classes.api_manager import ApiManager
from src.main.api.models.account_deposit_request import AccountDepositRequest
from src.main.api.db.crud.account_crud import AccountCrudDb as Account
from src.main.api.models.create_account_response import CreateAccountResponse
from src.main.api.models.create_user_request import CreateUserRequest
from src.main.api.generators.model_generator import RandomModelGenerator
from src.main.api.generators.test_data_generator import TestDataGenerator


class TestAccountDeposit:
    def test_account_deposit_valid(
            self, api_manager: ApiManager,
            create_user_request: CreateUserRequest, db_session: Session,
            create_user_account: CreateAccountResponse):

        deposit_amount = RandomModelGenerator.generate_field(AccountDepositRequest, "amount")

        expected_balance = create_user_account.balance + deposit_amount

        account_deposit_request = AccountDepositRequest(
            accountId=create_user_account.id, amount=deposit_amount)
        response_deposit = api_manager.user_steps.account_deposit_valid(
            account_deposit_request,
            create_user_request
        )
        assert response_deposit.balance == expected_balance, \
            "Баланс счёта в ответе API после пополнения не соответствует ожидаемому"

        account_from_db_after = Account.get_account_by_id(db_session, create_user_account.id)
        assert account_from_db_after.balance == expected_balance, \
            "Баланс счёта в БД после пополнения не соответствует ожидаемому"

    def test_user_deposit_invalid(
            self, api_manager: ApiManager,
            create_user_request: CreateUserRequest, db_session: Session, create_user_account: CreateAccountResponse):

        deposit_amount = TestDataGenerator.generate_invalid_deposit_amount()

        account_deposit_request = AccountDepositRequest(
            accountId=create_user_account.id, amount=deposit_amount)
        api_manager.user_steps.account_deposit_invalid(
            account_deposit_request,
            create_user_request
        )
        response_get_account_info = api_manager.user_steps.get_transactions(
            create_user_account.id,
            create_user_request
        )

        assert response_get_account_info.balance == 0, \
            "Баланс счета после неуспешного пополнения должен быть равен 0"

        account_from_db = Account.get_account_by_id(db_session, create_user_account.id)
        assert account_from_db.balance == 0, \
            "Баланс счета после неуспешного пополнения в БД должен быть равен 0"

