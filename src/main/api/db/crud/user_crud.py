from sqlalchemy.orm import Session
from src.main.api.db.models.user_table import User


class UserCrudDb:
    @staticmethod
    def get_user_by_username(db: Session, username: str) -> User | None:
        return db.query(User).filter(User.username == username).first()

    @staticmethod
    def create_user(db: Session, username: str, password: str, role: str) -> User:
        user = User(
            username=username,
            password=password,
            role=role
        )
        db.add(user) # До commit() - юзер сохранен в рамках сессии, но не сохоанен в db
        db.commit()  # изменение в db
        db.refresh(user) # подтянет актульные данные из db
        return user