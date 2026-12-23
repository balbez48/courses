
class CourseService:
    def __init__(self, course_repo, lesson_repo, lesson_progress_repo, facade):
        self.course_repo = course_repo
        self.lesson_repo = lesson_repo
        self.progress_repo = lesson_progress_repo
        self.facade = facade

    def add_course(self, data) -> dict:
        """Создает курс с уроками"""
        return self.facade.create_course(data)

    def add_lesson_in_course(self, course_id: int, data: dict) -> dict:
        """Добавить урок в указанный курс"""
        return self.lesson_repo.add_record(course_id, data)

    def get_lessons(self, course_id: int) -> list[dict]:
        """Получить все уроки на конкретном курсе"""
        course = self.course_repo.course_details(course_id)
        if course is None:
            raise LookupError(f"Курс {course_id} не найден")   # 404

        return self.lesson_repo.get_lessons(course_id)

    def get_courses_all(self) -> list:
        """Просматривать список курсов"""
        return self.course_repo.get_courses()

    def change_course(self, course_id: int, data: dict) -> dict:
        """Изменять информацию о курсах"""
        return self.course_repo.edit_record(course_id, data)

    def remove_course(self, course_id: int) -> dict:
        """Удалить курс"""
        return self.facade.delete_course_safely(course_id)

    def get_courses_popularity(self) -> list:
        """Фильт курсов по заполненности"""
        return self.facade.courses_fulled()

    def get_course_details(self, course_id: int) -> dict:
        """Получает информацию о курсе"""
        course = self.course_repo.course_details(course_id)
        return course

    def check_progress(self, course_id: int, user_id: int) -> dict:
        """Прогресс слушателя по курсу: пройденные уроки и процент."""
        if not self.enrollment_repo.is_enrolled(user_id, course_id):
            raise LookupError("Слушатель не записан на этот курс")

        total = self.lesson_repo.count_lessons(course_id)
        done = self.lesson_progress_repo.count_completed(user_id, course_id)

        progress = round(done / total * 100, 1) if total > 0 else 0.0

        return {
            "course_id": course_id,
            "total_lessons": total,
            "completed_lessons": done,
            "progress": progress,
        }