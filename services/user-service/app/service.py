from .models import User, BuilderUser

class UserService:
    def __init__(self, user_repository):
        self.user_repository = user_repository

    def create_user(self, name: str, email: str, role: str = "STUDENT") -> User:
        builder = BuilderUser()
        builder.set_form_data(name, email, role)
        user = builder.build()
        return self.user_repository.create(user)

    def get_user_by_id(self, user_id: int) -> User | None:
        return self.user_repository.get_by_id(user_id)

    def get_user_by_email(self, email: str) -> User | None:
        return self.user_repository.get_by_email(email)

    def update_user(self, user_id: int, name: str | None = None, email: str | None = None, role: str | None = None) -> User:
        user = self.user_repository.get_by_id(user_id)
        if not user:
            raise ValueError(f"Пользователь с id={user_id} не найден")

        builder = BuilderUser()
        builder.set_user_id(user_id)
        builder.set_form_data(name or user.name, email or user.email, role or user.role)
        updated_user = builder.build()
        return self.user_repository.update(updated_user)

    def delete_user(self, user_id: int) -> None:
        user = self.user_repository.get_by_id(user_id)
        if not user:
            raise ValueError(f"Пользователь с id={user_id} не найден")
        self.user_repository.delete(user_id)

    
