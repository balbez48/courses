from .models import User, BuilderUser
from .schemas import UserCreateData

class UserService:
    def __init__(self, user_repository, log_repository):
        self.user_repository = user_repository
        self.log_repository = log_repository

    def check_journal(self):
        """Получить все записи в журнале"""
        return self.log_repository.get_all_records()

    def create_user(self, data: UserCreateData) -> User:
        """Создать пользователя. Всегда создается STUDENT. Роли выдает ADMIN."""
        builder = BuilderUser()
        builder.set_form_data(data.name, data.email, data.role)
        user = builder.build()
        return self.user_repository.create_user(user)

    def get_user_by_id(self, user_id: int) -> User | None:
        """Получить пользователя по id"""
        return self.user_repository.get_user_by_id(user_id)

    def get_user_by_email(self, email: str) -> User | None:
        """Получить пользователя по email"""
        return self.user_repository.get_user_by_email(email)

    def update_user(self, user_id: int, name: str | None = None, email: str | None = None, role: str | None = None) -> User:
        user = self.user_repository.get_user_by_id(user_id)
        if not user:
            raise ValueError(f"Пользователь с id={user_id} не найден")

        builder = BuilderUser()
        builder.set_user_id(user_id)
        builder.set_form_data(name or user.name, email or user.email, role or user.role)
        updated_user = builder.build()
        return self.user_repository.update_user(updated_user)

    def delete_user(self, user_id: int) -> None:
        user = self.user_repository.get_user_by_id(user_id)
        if not user:
            raise ValueError(f"Пользователь с id={user_id} не найден")
        self.user_repository.delete_user(user_id)

    def get_user_list(self) -> list[User]:
        return self.user_repository.get_user_list()


    
