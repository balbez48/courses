from __future__ import annotations

from abc import ABC, abstractmethod
from typing import TYPE_CHECKING
from .models import LessonProgress

if TYPE_CHECKING:
    from .postgres import AuditRepository

    
class LessonProgressRepository(ABC):
    @abstractmethod
    def add_record(self, lesson: LessonProgress) -> LessonProgress:
        """Метод для создания записи в LessonProgress"""
        
    
    @abstractmethod
    def remove_record(self, lesson_id: int) -> bool:
        """Метод для удаления записи из LessonProgress"""
         


class LoggingLessonProgressRepository(LessonProgressRepository):
    def __init__(self, wrapped: LessonProgressRepository, log_report: AuditRepository):
        self._wrapped = wrapped
        self._log = log_report

    def add_record(self, user_id: int, lesson: LessonProgress) -> LessonProgress:
        completed_lesson = self._wrapped.add_record(lesson)

        self._log.log_action(
            user_id=user_id,
            action_type='CREATE',
            entity_name='LESSON_PROGRESS',
            entity_id=completed_lesson.id
        )

        return completed_lesson
        
    def remove_record(self, user_id: int, lesson_id: int) -> bool:
        is_deleted = self._wrapped.remove_record(lesson_id)

        if is_deleted:
            self._log.log_action(
                user_id=user_id,
                action_type='DELETE',
                entity_name='LESSON_PROGRESS',
                entity_id=lesson_id
            )

        return is_deleted

