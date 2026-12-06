from sqlalchemy.orm import Session

from src.main.api.classes.api_manager import ApiManager
from src.main.api.models.account_transfer_request import AccountTransferRequest
from src.main.api.db.crud.account_crud import AccountCrudDb as Account
from src.main.api.models.create_user_request import CreateUserRequest
from src.main.api.models.create_account_response import CreateAccountResponse
from src.main.api.generators.test_data_generator import TestDataGenerator


class TestUserTransfer:
    def test_user_transfer_valid(
            self, api_manager: ApiManager, create_user_request: CreateUserRequest,
            db_session: Session, create_account_for_transfer: tuple[CreateAccountResponse, CreateAccountResponse]):

        account_from, account_to, balance_from, balance_to = create_account_for_transfer

        transfer_amount = TestDataGenerator.generate_transfer_amount(balance_from)

        account_transfer_request = AccountTransferRequest(
            fromAccountId=account_from.id,
            toAccountId=account_to.id,
            amount=transfer_amount
        )
        response_transfer = api_manager.user_steps.user_account_transfer_valid(
            account_transfer_request,
            create_user_request
        )
        expected_balance_from = balance_from - transfer_amount
        expected_balance_to = balance_to + transfer_amount

        assert response_transfer.fromAccountIdBalance == expected_balance_from, \
            "Баланс счёта отправителя в ответе API после перевода не соответствует ожидаемому"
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

        assert response_info_from.balance == expected_balance_from, \
            "Баланс счёта отправителя в ответе API после перевода не соответствует ожидаемому"
        assert response_info_to.balance == expected_balance_to, \
            "Баланс счёта получателя в ответе API после перевода не соответствует ожидаемому"

        account_db_from = Account.get_account_by_id(db_session, account_from.id)
        account_db_to = Account.get_account_by_id(db_session, account_to.id)

        assert account_db_from is not None, \
            "Счёт отправителя не найден в БД после перевода"
        assert account_db_to is not None, \
            "Счёт получателя не найден в БД после перевода"
        assert account_db_from.balance == expected_balance_from, \
            "Баланс счёта отправителя в БД после перевода не соответствует ожидаемому"
        assert account_db_to.balance == expected_balance_to, \
            "Баланс счёта получателя в БД после перевода не соответствует ожидаемому"

    def test_user_transfer_invalid(
            self, api_manager: ApiManager, create_user_request: CreateUserRequest,
            db_session: Session, create_account_for_transfer: tuple[CreateAccountResponse, CreateAccountResponse]):

        account_from, account_to, balance_from, balance_to = create_account_for_transfer

        transfer_amount = TestDataGenerator.generate_invalid_transfer_amount()

        account_transfer_request = AccountTransferRequest(
            fromAccountId=account_from.id,
            toAccountId=account_to.id,
            amount=transfer_amount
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

        assert response_info_from.balance == balance_from, \
            "Баланс счёта отправителя в ответе API не должен измениться после неуспешного перевода"
        assert response_info_to.balance == balance_to, \
            "Баланс счёта получателя в ответе API не должен измениться после неуспешного перевода"

        account_db_from_after = Account.get_account_by_id(db_session, account_from.id)
        assert account_db_from_after.balance == balance_from, \
            "Баланс счёта отправителя в БД не должен измениться после неуспешного перевода"

        account_db_to_after = Account.get_account_by_id(db_session, account_to.id)
        assert account_db_to_after.balance == balance_to, \
            "Баланс счёта получателя в БД не должен измениться после неуспешного перевода"
