import pytest
from src.main.api.models.create_user_request import CreateUserRequest
from src.main.api.models.create_user_request import CreateUserRequestCredit
from src.main.api.generators.model_generator import RandomModelGenerator
from src.main.api.db.crud.account_crud import AccountCrudDb as Account
from src.main.api.models.account_deposit_request import AccountDepositRequest
from src.main.api.models.account_credit_request import AccountCreditRequest
from src.main.api.db.crud.transaction_crud import TransactionCrudDb
from src.main.api.db.crud.credit_crud import CreditCrudDb as Credit
from src.main.api.generators.test_data_generator import TestDataGenerator


@pytest.fixture
def random_user_request():
    return RandomModelGenerator.generate(CreateUserRequest)


@pytest.fixture
def create_user_request(api_manager):
    user_request = RandomModelGenerator.generate(CreateUserRequest)
    api_manager.admin_steps.create_user(user_request)
    return user_request


@pytest.fixture
def create_credit_user_request(api_manager):
    user_request = RandomModelGenerator.generate(CreateUserRequestCredit)
    api_manager.admin_steps.create_user(user_request)
    return user_request


@pytest.fixture
def create_user_account(api_manager, db_session, create_user_request):
    create_account = api_manager.user_steps.create_user_account(create_user_request)
    account_from_db = Account.get_account_by_id(db_session, create_account.id)
    assert create_account.balance == 0, \
        "Начальный баланс счёта должен быть равен 0"
    assert account_from_db is not None, \
        "Счёт не найден в БД"
    assert account_from_db.balance == 0, \
        "Начальный баланс счёта в БД должен быть равен 0"
    return create_account


@pytest.fixture
def create_user_account_for_credit(api_manager, db_session, create_credit_user_request):
    create_account = api_manager.user_steps.create_user_account(create_credit_user_request)
    account_from_db = Account.get_account_by_id(db_session, create_account.id)
    assert create_account.balance == 0, (""
                                         "Начальный баланс счёта должен быть равен 0")
    assert account_from_db is not None, \
        "Счёт не найден в БД"
    assert account_from_db.balance == 0, \
        "Начальный баланс счёта в БД должен быть равен 0"
    return create_account


@pytest.fixture
def create_account_for_transfer(api_manager, db_session, create_user_request):
    create_account_from = api_manager.user_steps.create_user_account(create_user_request)
    create_account_to = api_manager.user_steps.create_user_account(create_user_request)
    account_from_db_before = Account.get_account_by_id(db_session, create_account_from.id)
    account_to_db_before = Account.get_account_by_id(db_session, create_account_to.id)

    assert account_from_db_before.balance == 0, \
        "Начальный баланс счёта отправителя в БД должен быть равен 0"
    assert account_to_db_before.balance == 0, \
        "Начальный баланс счёта получателя в БД должен быть равен 0"
    assert create_account_from.balance == 0, \
        "Начальный баланс счёта отправителя должен быть равен 0"
    assert create_account_to.balance == 0, \
        "Начальный баланс счёта получателя должен быть равен 0"
    deposit_amount_from = RandomModelGenerator.generate_field(AccountDepositRequest, "amount")
    account_deposit_request = AccountDepositRequest(accountId=create_account_from.id, amount=deposit_amount_from)
    expected_balance_from = create_account_from.balance + deposit_amount_from
    deposit_amount_to = RandomModelGenerator.generate_field(AccountDepositRequest, "amount")
    expected_balance_to = create_account_to.balance + deposit_amount_to
    deposit_from = api_manager.user_steps.account_deposit_valid(account_deposit_request, create_user_request)
    account_deposit_request = AccountDepositRequest(accountId=create_account_to.id, amount=deposit_amount_to)
    deposit_to = api_manager.user_steps.account_deposit_valid(account_deposit_request, create_user_request)
    account_from_db_after = Account.get_account_by_id(db_session, create_account_from.id)
    account_to_db_after = Account.get_account_by_id(db_session, create_account_to.id)

    assert deposit_from.balance == expected_balance_from, \
        "Баланс счёта отправителя в ответе API после пополнения не соответствует ожидаемому"
    assert deposit_to.balance == expected_balance_to, \
        "Баланс счёта получателя в ответе API после пополнения не соответствует ожидаемому"
    assert account_from_db_after is not None, \
        "Счёт отправителя должен существовать в БД после пополнения"
    assert account_to_db_after is not None, \
        "Счёт получателя должен существовать в БД после пополнения"
    assert account_from_db_after.balance == expected_balance_from, \
        "Баланс счёта отправителя в БД после пополнения не соответствует ожидаемому"
    assert account_to_db_after.balance == expected_balance_to, \
        "Баланс счёта получателя в БД после пополнения не соответствует ожидаемому"

    return create_account_from, create_account_to, expected_balance_from, expected_balance_to


@pytest.fixture
def create_credit_for_repay(api_manager, db_session, create_credit_user_request, create_user_account_for_credit):

    credit_term = TestDataGenerator.generate_credit_term()
    credit_amount = TestDataGenerator.generate_credit_amount()

    account_credit_request = AccountCreditRequest(
        accountId=create_user_account_for_credit.id,
        amount=credit_amount,
        termMonths=credit_term
    )

    credit_response = api_manager.user_steps.credit_valid(
        account_credit_request,
        create_credit_user_request
    )

    assert credit_response.amount == credit_amount, \
        'Сумма кредита в ответе API не совпадает с суммой из запроса'

    assert create_user_account_for_credit.id == credit_response.id, \
        'ID счёта в ответе создания счёта не совпадает с ID счёта в ответе оформления кредита'

    transaction_db = TransactionCrudDb.get_transaction_by_account_id(
        db_session, create_user_account_for_credit.id
    )
    credit_db = Credit.get_credit_by_account_id(
        db_session, create_user_account_for_credit.id
    )
    account_db_after = Account.get_account_by_id(
        db_session, create_user_account_for_credit.id
    )

    assert account_db_after.balance == credit_amount, \
        "Баланс счёта в БД после получения кредита не совпадает с суммой кредита"

    assert transaction_db.to_account_id == credit_db.account_id, \
        'ID аккаунта транзакции не соответствует ID аккаунта кредита'

    assert credit_db.balance == -credit_amount, \
        "Баланс кредита в БД после оформления не совпадает с ожидаемым"

    assert credit_db.term_months == credit_term, \
        "Срок кредита должен быть равен ожидаемому сроку"

    return credit_response, credit_amount, credit_term
