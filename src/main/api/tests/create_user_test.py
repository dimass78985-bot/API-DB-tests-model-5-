import pytest

from sqlalchemy.orm import Session
from src.main.api.classes.api_manager import ApiManager
from src.main.api.models.create_user_request import CreateUserRequest
from src.main.api.db.crud.user_crud import UserCrudDb as User


@pytest.mark.api
class TestCreateUser:

    def test_create_user_valid(
            self, api_manager: ApiManager,
            random_user_request: CreateUserRequest,
            db_session: Session):
        response = api_manager.admin_steps.create_user(random_user_request)

        assert random_user_request.username == response.username, \
            'username в ответе API не совпадает с отправленным username'

        assert random_user_request.role == response.role, \
            'role в ответе API не совпадает с отправленным role'

        user_from_db = User.get_user_by_username(db_session, random_user_request.username)
        assert user_from_db.username == random_user_request.username, \
            'Созданного пользователя нет в БД'

    @pytest.mark.parametrize(
        'username,password', [
            ('абв', 'Pas!sw0rd'),
            ('ab', 'Pas!sw0rd'),
            ('Maxx1', 'Pas!sw0rд'),
            ('Maxx2', 'Pas!sw0'),
            ('Maxx3', 'pas!sw0rd'),
            ('Maxx4', 'PAS!SW0RD'),
            ('Maxx5', 'PASSSW0RD'),
            ('Maxx6', 'PAS!SWRRD'),

        ]
    )
    def test_create_user_invalid(self, db_session: Session, api_manager: ApiManager, username: str, password: str):
        create_user_request = CreateUserRequest(username=username, password=password, role="ROLE_USER")
        api_manager.admin_steps.create_user_invalid(create_user_request)

        user_from_db = User.get_user_by_username(db_session, create_user_request.username)

        assert user_from_db is None, \
            "Невалидный пользователь не должен создаваться в БД"
