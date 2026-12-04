import pytest
from src.main.api.models.create_user_request import CreateUserRequest
from src.main.api.models.create_user_request import CreateUserRequestCredit
from src.main.api.generators.model_generator import RandomModelGenerator
from src.main.api.db.crud.account_crud import AccountCrudDb as Account
from src.main.api.models.account_deposit_request import AccountDepositRequest
from src.main.api.models.account_credit_request import AccountCreditRequest
from src.main.api.db.crud.transaction_crud import TransactionCrudDb
from src.main.api.db.crud.credit_crud import CreditCrudDb as Credit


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

    account_deposit_request = AccountDepositRequest(accountId=create_account_from.id, amount=3000)
    deposit_from = api_manager.user_steps.account_deposit_valid(account_deposit_request, create_user_request)
    account_deposit_request = AccountDepositRequest(accountId=create_account_to.id, amount=1000)
    deposit_to = api_manager.user_steps.account_deposit_valid(account_deposit_request, create_user_request)
    account_from_db_after = Account.get_account_by_id(db_session, create_account_from.id)
    account_to_db_after = Account.get_account_by_id(db_session, create_account_to.id)

    assert deposit_from.balance == 3000, \
        "Баланс счёта отправителя после пополнения по API должен быть равен 3000"
    assert deposit_to.balance == 1000, \
        "Баланс счёта получателя после пополнения по API должен быть равен 1000"
    assert account_from_db_after is not None, \
        "Счёт отправителя должен существовать в БД после пополнения"
    assert account_to_db_after is not None, \
        "Счёт получателя должен существовать в БД после пополнения"
    assert account_from_db_after.balance == 3000, \
        "Баланс счёта отправителя после пополнения в БД должен быть равен 3000"
    assert account_to_db_after.balance == 1000, \
        "Баланс счёта получателя после пополнения в БД должен быть равен 1000"

    return create_account_from, create_account_to


@pytest.fixture
def create_credit_for_repay(api_manager, db_session, create_credit_user_request, create_user_account_for_credit):

    account_credit_request = AccountCreditRequest(
        accountId=create_user_account_for_credit.id,
        amount=5000,
        termMonths=12
    )
    credit_response = api_manager.user_steps.credit_valid(account_credit_request, create_credit_user_request)

    assert credit_response.amount == 5000, \
        'Сумма кредита должа быть равна 5000'
    assert create_user_account_for_credit.id == credit_response.id, \
        'ID счёта в ответе создания счёта не совпадает с ID счёта в ответе оформления кредита'

    transaction_db = TransactionCrudDb.get_transaction_by_account_id(db_session, create_user_account_for_credit.id)
    credit_db = Credit.get_credit_by_account_id(db_session, create_user_account_for_credit.id)
    account_db_after = Account.get_account_by_id(db_session, create_user_account_for_credit.id)

    assert account_db_after.balance == 5000, \
        "Баланс счета в БД после получения кредита должен быть равен 5000"
    assert transaction_db.to_account_id == credit_db.account_id, \
        'ID аккаунта транзакции не соответствует ID аккаунту кредита'
    assert credit_db.balance == -5000, \
        "Баланс кредита в БД должен быть равен -5000"
    assert credit_db.term_months == 12, \
        "Срок кредита должен быть равен 12 месяцев"
    return credit_response
