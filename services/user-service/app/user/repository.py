from __future__ import annotations

from abc import ABC, abstractmethod
from typing import TYPE_CHECKING

from .models import User, BuilderUser

if TYPE_CHECKING:
    from .postgres import AuditRepository


class UserRepository(ABC):
    @abstractmethod
    def get_user_by_id(self, user_id: int) -> User | None:
        """Метод для получения пользователя по ID"""

    @abstractmethod
    def get_user_by_email(self, email: str) -> User | None:
        """Метод для получения пользователя по email, где хеш = null"""

    @abstractmethod
    def get_credentials_by_email(self, email: str) -> User | None:
        """Метод для получения полного пользователя по email"""

    @abstractmethod
    def create_user(self, user: User) -> User:
        """Метод для создания пользователя"""

    @abstractmethod
    def update_user(self, user: User) -> dict:
        """
        Изменение в объекте User полей name и/или email

        В качестве ответа словарь с полями:
        updated: true/false,
        name,
        email,
        """

    @abstractmethod
    def change_role(self, user_id: int, role: str) -> dict:
        """
        Изменение поля role в объекте User

        В качестве ответа словарь с полями: 
        name,
        email,
        role
        """

    @abstractmethod
    def delete_user(self, user_id: int) -> None:
        """Метод для удаления пользователя"""

    @abstractmethod
    def get_user_list(self) -> list[User]:
        """Метод получения списка пользователей"""


class LoggingUserRepository(UserRepository):
    def __init__(self, wrapped: UserRepository, log_report: AuditRepository):
        self._wrapped = wrapped
        self._log = log_report

    def get_user_by_id(self, user_id: int) -> User | None:
        return self._wrapped.get_user_by_id(user_id)

    def get_user_by_email(self, email: str) -> User | None:
        return self._wrapped.get_user_by_email(email)

    def get_credentials_by_email(self, email: str) -> User | None:
        return self._wrapped.get_credentials_by_email(email)

    def create_user(self, user: User) -> User:
        created_user = self._wrapped.create_user(user)

        self._log.log_action(
                    user_id=created_user.user_id,
                    action_type='CREATE',
                    entity_name='USER',
                    entity_id=created_user.user_id
        )

        return created_user

    def update_user(self, user: User) -> dict:
        updated_user = self._wrapped.update_user(user)

        self._log.log_action(
                    user_id=updated_user["user_id"],
                    action_type='UPDATE',
                    entity_name='USER',
                    entity_id=updated_user["user_id"],
        )
        return updated_user

    def change_role(self, user_id: int, role: str) -> dict:
        updated_role = self._wrapped.change_role(user_id, role)
        
        self._log.log_action(
                    user_id=updated_role["user_id"],
                    action_type='UPDATE_ROLE',
                    entity_name='USER',
                    entity_id=updated_role["user_id"],
        )
        return updated_role

    def delete_user(self, user_id: int) -> None:
        deleted_user = self._wrapped.delete_user(user_id)

        self._log.log_action(
            user_id=deleted_user.user_id,
            action_type='DELETE',
            entity_name='USER',
            entity_id=deleted_user.user_id
        )

        return deleted_user

    def get_user_list(self) -> list[User]:
        return self._wrapped.get_user_list()