import pytest
from src.main.api.models.login_user_request import LoginUserRequest


@pytest.mark.api
class TestUserLogin:
    def test_login_admin(self, api_manager):
        login_user_request = LoginUserRequest(
            username="admin",
            password="123456"
        )

        response = api_manager.admin_steps.login(login_user_request)

        assert login_user_request.username == response.user.username, \
            "Username в ответе API не совпадает с username отправленного запроса"
        assert response.user.role == 'ROLE_ADMIN', \
            "Роль пользователя в ответе API должна быть ROLE_ADMIN"

    def test_login_user(self, api_manager, create_user_request):

        response = api_manager.admin_steps.login(create_user_request)

        assert create_user_request.username == response.user.username, \
            "Username в ответе API не совпадает с username созданного пользователя"
        assert response.user.role == "ROLE_USER", \
            "Роль пользователя в ответе API должна быть ROLE_USER"
