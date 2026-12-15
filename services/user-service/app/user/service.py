from .models import User, BuilderUser
from .schemas import UserCreateData, UserUpdateData, LoginData
from .security import hash_password, verify_password

class UserNotFound(Exception):
    pass

class UserService:
    def __init__(self, user_repository, log_repository):
        self.user_repository = user_repository
        self.log_repository = log_repository

    def check_journal(self) -> list:
        return self.log_repository.get_all_records()

    def create_user(self, data: UserCreateData) -> dict:
        """Создать пользователя. Всегда создается STUDENT. Роли выдает ADMIN."""

        builder = BuilderUser()
        builder.set_form_data(data.name, data.email)
        builder.set_user_password(hash_password(data.password))
        user = builder.build()
        return self.user_repository.create_user(user)

    def authenticate(self, email: str, password: str) -> User | None:
        user = self.user_repository.get_credentials_by_email(email)
        print("user:", user)
        print("hash:", getattr(user, "password_hash", "НЕТ ПОЛЯ"))
        if user is None or not verify_password(password, user.password_hash):
            return None
        return user

    def get_user_by_id(self, user_id: int) -> User | None:
        return self.user_repository.get_user_by_id(user_id)

    def get_user_by_email(self, email: str) -> User | None:
        return self.user_repository.get_user_by_email(email)

    def get_credentials_by_email(self, email: str) -> User | None:
        return self.user_repository.get_credentials_by_email(email)

    def update_user(self, user_id: int, data: UserUpdateData) -> dict:
        user = self.user_repository.get_user_by_id(user_id)
        if not user:
            raise ValueError(f"Пользователь с id={user_id} не найден")

        builder = BuilderUser()
        builder.set_user_id(user_id)
        builder.set_form_data(data.name or user.name, data.email or user.email)
        updated_user = builder.build()
        return self.user_repository.update_user(updated_user)


    def change_role(self, user_id: int, role: str):
        result = self.user_repository.change_role(user_id, role)
        if result is None:
            raise UserNotFound(f"Пользователь с id={user_id} не найден")
        return result

    def delete_user(self, user_id: int) -> bool:
        user = self.user_repository.get_user_by_id(user_id)
        if not user:
            raise ValueError(f"Пользователь с id={user_id} не найден")
        return self.user_repository.delete_user(user_id)

    def get_user_list(self) -> list[User]:
        return self.user_repository.get_user_list()

   

    


    
