from sqlalchemy.orm import Session

from src.main.api.classes.api_manager import ApiManager
from src.main.api.models.account_transfer_request import AccountTransferRequest
from src.main.api.models.account_deposit_request import AccountDepositRequest
from src.main.api.db.crud.account_crud import AccountCrudDb as Account
from src.main.api.models.create_user_request import CreateUserRequest


class TestUserTransfer:
    def test_user_transfer_valid(
            self, api_manager: ApiManager, create_user_request: CreateUserRequest,
            db_session: Session):
        response_account_from = api_manager.user_steps.create_user_account(create_user_request)
        assert response_account_from.balance == 0, "Баланс счета отправителя по API должен быть равен 0"

        response_account_to = api_manager.user_steps.create_user_account(create_user_request)

        assert response_account_to.balance == 0, "Баланс счета получателя по API должен быть равен 0"

        account_deposit_request = AccountDepositRequest(
            accountId=response_account_from.id, amount=3000)
        response_deposit_from = api_manager.user_steps.account_deposit_valid(
            account_deposit_request,
            create_user_request
        )

        assert response_deposit_from.balance == 3000, "Баланс счета отправителя по API должен быть равен 3000"

        account_deposit_request = AccountDepositRequest(
            accountId=response_account_to.id, amount=1000)
        response_deposit_to = api_manager.user_steps.account_deposit_valid(
            account_deposit_request,
            create_user_request
        )

        assert response_deposit_to.balance == 1000, "Баланс счета получателя по API должен быть равен 1000"

        account_transfer_request = AccountTransferRequest(
            fromAccountId=response_account_from.id,
            toAccountId=response_account_to.id,
            amount=500
        )
        response_transfer = api_manager.user_steps.user_account_transfer_valid(
            account_transfer_request,
            create_user_request
        )

        assert response_transfer.fromAccountIdBalance == 2500, "Баланс счёта отправителя в ответе API после перевода должен быть равен 2500"
        assert response_transfer.fromAccountId == response_account_from.id, "ID счёта отправителя в ответе API не совпадает с ID исходного счёта"
        assert response_transfer.toAccountId == response_account_to.id, "ID счёта получателя в ответе API не совпадает с ID счёта получателя"

        response_info_from = api_manager.user_steps.get_transactions(
            response_account_from.id,
            create_user_request
        )

        response_info_to = api_manager.user_steps.get_transactions(
            response_account_to.id,
            create_user_request
        )

        assert response_info_from.balance == 2500, "Баланс счёта отправителя в ответе API после перевода должен быть равен 2500"
        assert response_info_to.balance == 1500, "Баланс счёта получателя в ответе API после перевода должен быть равен 1500"

        account_db_from = Account.get_account_by_id(db_session, response_account_from.id)
        assert account_db_from.balance == 2500, "Баланс счёта отправителя в БД после перевода должен быть равен 2500"

        account_db_to = Account.get_account_by_id(db_session, response_account_to.id)
        assert account_db_to.balance == 1500, "Баланс счёта получателя в БД после перевода должен быть равен 1500"

    def test_user_transfer_invalid(
            self, api_manager: ApiManager, create_user_request: CreateUserRequest,
            db_session: Session):
        response_account_from = api_manager.user_steps.create_user_account(create_user_request)
        assert response_account_from.balance == 0, "Начальный баланс счёта отправителя в ответе API должен быть равен 0"

        response_account_to = api_manager.user_steps.create_user_account(create_user_request)

        assert response_account_to.balance == 0, "Начальный баланс счёта получателя в ответе API должен быть равен 0"

        account_deposit_request = AccountDepositRequest(
            accountId=response_account_from.id, amount=3000)
        response_deposit_from = api_manager.user_steps.account_deposit_valid(
            account_deposit_request,
            create_user_request
        )

        assert response_deposit_from.balance == 3000, "Баланс счёта отправителя в ответе API после пополнения должен быть равен 3000"

        account_deposit_request = AccountDepositRequest(
            accountId=response_account_to.id, amount=1000)
        response_deposit_to = api_manager.user_steps.account_deposit_valid(
            account_deposit_request,
            create_user_request
        )

        assert response_deposit_to.balance == 1000, "Баланс счёта получателя в ответе API после пополнения должен быть равен 1000"

        account_db_from_before = Account.get_account_by_id(db_session, response_account_from.id)
        assert account_db_from_before.balance == 3000, "Баланс счёта отправителя в БД до неуспешного перевода должен быть равен 3000"

        account_db_to_before = Account.get_account_by_id(db_session, response_account_to.id)
        assert account_db_to_before.balance == 1000, "Баланс счёта получателя в БД до неуспешного перевода должен быть равен 1000"

        account_transfer_request = AccountTransferRequest(
            fromAccountId=response_account_from.id,
            toAccountId=response_account_to.id,
            amount=499
        )
        api_manager.user_steps.user_account_transfer_invalid(
            account_transfer_request,
            create_user_request
        )

        response_info_from = api_manager.user_steps.get_transactions(
            response_account_from.id,
            create_user_request
        )

        response_info_to = api_manager.user_steps.get_transactions(
            response_account_to.id,
            create_user_request
        )

        assert response_info_from.balance == 3000, "Баланс счёта отправителя в ответе API не должен измениться после неуспешного перевода"
        assert response_info_to.balance == 1000, "Баланс счёта получателя в ответе API не должен измениться после неуспешного перевода"

        account_db_from_after = Account.get_account_by_id(db_session, response_account_from.id)
        assert account_db_from_after.balance == 3000, "Баланс счёта отправителя в БД не должен измениться после неуспешного перевода"

        account_db_to_after = Account.get_account_by_id(db_session, response_account_to.id)
        assert account_db_to_after.balance == 1000, "Баланс счёта получателя в БД не должен измениться после неуспешного перевода"
