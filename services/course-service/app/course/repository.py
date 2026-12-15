from __future__ import annotations

from abc import ABC, abstractmethod
from typing import TYPE_CHECKING
from .models import Course

if TYPE_CHECKING:
    from .postgres import AuditRepository

class CourseRepository(ABC):
    @abstractmethod
    def course_details(self, id: int) -> Course:
        """Метод для получения подробной информации о курсе""" 

    @abstractmethod
    def get_courses(self) -> list[dict]:
        """Метод для получения списка курсов"""

    @abstractmethod
    def courses_filled(self) -> list[dict]:
        """Метод для получения списка популярных курсов
        (пока фильтрация происходить по max_capacity)
        """

    @abstractmethod
    def add_record(self, course: Course) -> Course:
        """Метод для создания записи в Course(создание курса)"""
    
    @abstractmethod
    def remove_record(self, id: int) -> bool:
        """Метод для удаления записи из Course(удаление курса)"""
        
    @abstractmethod
    def edit_record(self, id: int, data: dict) -> Course:
        """
        Метод для изменения записи в Course

        Изменяет поля: "name_course", "description", "hours", "max_capacity"
        Можно передать любое подмножество этих полей.
        """


class LoggingCourseRepository(CourseRepository):
    def __init__(self, wrapped: CourseRepository, log_report: AuditRepository):
        self._wrapped = wrapped
        self._log = log_report

    def course_details(self, id: int) -> Course:
        return self._wrapped.course_details(id)

    def get_courses(self) -> list[dict]:
        return self._wrapped.get_courses() 

    def courses_filled(self) -> list[dict]:
        return self._wrapped.courses_filled()    

    def add_record(self, course: Course) -> Course:
        created_course = self._wrapped.add_record(course)

        self._log.log_action(
            user_id=1,
            action_type='CREATE',
            entity_name='COURSE',
            entity_id=created_course.id
        )

        return created_course
        
    def remove_record(self, id: int) -> bool:
        is_deleted = self._wrapped.remove_record(id)

        if is_deleted:
            self._log.log_action(
                user_id=1,
                action_type='DELETE',
                entity_name='COURSE',
                entity_id=id
            )

        return is_deleted
    
    def edit_record(self, id: int, data: dict) -> Course:
        updated_course = self._wrapped.edit_record(id, data)

        self._log.log_action(
            user_id=1,
            action_type='EDIT',
            entity_name='COURSE',
            entity_id=id
        )

        return updated_course