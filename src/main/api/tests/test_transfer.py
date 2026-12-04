from sqlalchemy.orm import Session

from src.main.api.classes.api_manager import ApiManager
from src.main.api.models.account_transfer_request import AccountTransferRequest
from src.main.api.db.crud.account_crud import AccountCrudDb as Account
from src.main.api.models.create_user_request import CreateUserRequest
from src.main.api.models.create_account_response import CreateAccountResponse


class TestUserTransfer:
    def test_user_transfer_valid(
            self, api_manager: ApiManager, create_user_request: CreateUserRequest,
            db_session: Session, create_account_for_transfer: tuple[CreateAccountResponse, CreateAccountResponse]):

        account_from, account_to = create_account_for_transfer
        account_transfer_request = AccountTransferRequest(
            fromAccountId=account_from.id,
            toAccountId=account_to.id,
            amount=500
        )
        response_transfer = api_manager.user_steps.user_account_transfer_valid(
            account_transfer_request,
            create_user_request
        )

        assert response_transfer.fromAccountIdBalance == 2500, \
            "Баланс счёта отправителя в ответе API после перевода должен быть равен 2500"
        assert response_transfer.fromAccountId == account_from.id, \
            "ID счёта отправителя в ответе API не совпадает с ID исходного счёта"
        assert response_transfer.toAccountId == account_to.id, \
            "ID счёта получателя в ответе API не совпадает с ID счёта получателя"

        response_info_from = api_manager.user_steps.get_transactions(
            account_from.id,
            create_user_request
        )

        response_info_to = api_manager.user_steps.get_transactions(
            account_to.id,
            create_user_request
        )

        assert response_info_from.balance == 2500, \
            "Баланс счёта отправителя в ответе API после перевода должен быть равен 2500"
        assert response_info_to.balance == 1500, \
            "Баланс счёта получателя в ответе API после перевода должен быть равен 1500"

        account_db_from = Account.get_account_by_id(db_session, account_from.id)
        account_db_to = Account.get_account_by_id(db_session, account_to.id)

        assert account_db_from is not None, \
            "Счёт отправителя не найден в БД после перевода"
        assert account_db_to is not None, \
            "Счёт получателя не найден в БД после перевода"
        assert account_db_from.balance == 2500, \
            "Баланс счёта отправителя в БД после перевода должен быть равен 2500"
        assert account_db_to.balance == 1500, \
            "Баланс счёта получателя в БД после перевода должен быть равен 1500"

    def test_user_transfer_invalid(
            self, api_manager: ApiManager, create_user_request: CreateUserRequest,
            db_session: Session,create_account_for_transfer: tuple[CreateAccountResponse, CreateAccountResponse]):

        account_from, account_to = create_account_for_transfer
        account_transfer_request = AccountTransferRequest(
            fromAccountId=account_from.id,
            toAccountId=account_to.id,
            amount=499
        )
        api_manager.user_steps.user_account_transfer_invalid(
            account_transfer_request,
            create_user_request
        )

        response_info_from = api_manager.user_steps.get_transactions(
            account_from.id,
            create_user_request
        )

        response_info_to = api_manager.user_steps.get_transactions(
            account_to.id,
            create_user_request
        )

        assert response_info_from.balance == 3000, \
            "Баланс счёта отправителя в ответе API не должен измениться после неуспешного перевода"
        assert response_info_to.balance == 1000, \
            "Баланс счёта получателя в ответе API не должен измениться после неуспешного перевода"

        account_db_from_after = Account.get_account_by_id(db_session, account_from.id)
        assert account_db_from_after.balance == 3000, \
            "Баланс счёта отправителя в БД не должен измениться после неуспешного перевода"

        account_db_to_after = Account.get_account_by_id(db_session, account_to.id)
        assert account_db_to_after.balance == 1000, \
            "Баланс счёта получателя в БД не должен измениться после неуспешного перевода"
