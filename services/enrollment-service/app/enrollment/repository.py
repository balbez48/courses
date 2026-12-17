from __future__ import annotations

from abc import ABC, abstractmethod
from typing import TYPE_CHECKING

from .models import Enrollment

if TYPE_CHECKING:
    from .postgres import AuditRepository


class EnrollmentRepository(ABC):
    @abstractmethod
    def get_enrollments_by_listener(self, listener_id: int) -> list[Enrollment]:
        """Метод для получения списка курсов, на которые записан слушатель"""

    @abstractmethod
    def get_enrollment(self, listener_id: int, course_id: int) -> Enrollment | None:
        """Метод для получения записи о слушателе на курсе"""

    @abstractmethod
    def get_listeners_by_course(self, course_id: int) -> int:
        """Метод для получения количества слушателей по ID курса и со статусом ENROLLED"""

    @abstractmethod
    def add_record(self, record: Enrollment) -> Enrollment:
        """Метод для добавления записи в Enrollment"""
        
    @abstractmethod
    def edit_record(self, record_id: int, data: dict) -> Enrollment:
        """
        Метод для изменения записи в Enrollment

        Изменяет поля: "status"
        """ 


class LoggingEnrollmentRepository(EnrollmentRepository):
    def __init__(self, wrapped: EnrollmentRepository, log_report: AuditRepository):
        self._wrapped = wrapped
        self._log = log_report

    def get_enrollments_by_listener(self, listener_id: int) -> list[Enrollment]:
        return self._wrapped.get_enrollments_by_listener(listener_id)

    def get_enrollment(self, listener_id: int, course_id: int) -> Enrollment | None:
        return self._wrapped.get_enrollment(listener_id, course_id)

    def get_listeners_by_course(self, course_id: int) -> int:
        return self._wrapped.get_listeners_by_course(course_id)

    def add_record(self, enrollment: Enrollment) -> Enrollment:
        created_enrollment = self._wrapped.add_record(enrollment)

        # Добавили объект в таблицу -> Получили ID созданного объекта -> Логируем действие

        self._log.log_action(
            user_id=enrollment.id,
            action_type='CREATE',
            entity_name='ENROLLMENT',
            entity_id=created_enrollment.listener_id
        )

        return created_enrollment
    
    def edit_record(self, enrollment_id: int, data: dict) -> Enrollment:
        updated_enrollment = self._wrapped.edit_record(enrollment_id, data)

        self._log.log_action(
            user_id=1,
            action_type='EDIT',
            entity_name='ENROLLMENT',
            entity_id=enrollment_id
        )

        return updated_enrollment

