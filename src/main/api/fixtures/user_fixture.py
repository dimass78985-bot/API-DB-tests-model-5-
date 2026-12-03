import pytest
from src.main.api.models.create_user_request import CreateUserRequest
from src.main.api.models.create_user_request import CreateUserRequestCredit
from src.main.api.generators.model_generator import RandomModelGenerator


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
