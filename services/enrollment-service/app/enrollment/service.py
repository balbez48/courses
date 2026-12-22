from .models import BuilderEnrollment
from datetime import date

class EnrollmentService:
    def __init__(self, repository, log_repository, course_client, user_client):
        self.repository = repository
        self.log_repository = log_repository
        self.course_client = course_client
        self.user_client = user_client

    def check_journal(self):
        """Получить все записи в журнале"""
        return self.log_repository.get_all_records()

    def enroll_listener(self, listener_id: int, course_id: int):
        course = self.course_client.get_course(course_id)   # 404 -> CourseNotFoundError
        max_capacity = course["max_capacity"]

        enrollment = (BuilderEnrollment()
                    .set_listener_id(listener_id)
                    .set_course_id(course_id)
                    .set_form_data(enrollment_date=date.today(),
                                    finish_date=None,
                                    status="ENROLLED")
                    .build())

        return self.repository.enroll_if_free(enrollment, max_capacity)

    def get_stats(self) -> list:
        """Возвращает список из словарей {course_id, enrolled}"""
        return self.repository.get_stats()

    def get_listeners_by_course(self, course_id):
        """Получить список слушателей на указанном курсе"""
        return self.repository.get_listeners_by_course(course_id) 

    def get_courses_for_listener(self, listener_id):
        """Получить список курсов, на которые записан слушатель"""
        return self.repository.get_enrollments_by_listener(listener_id)

    def unenroll_listener(self, listener_id, course_id):
        """Отписка слушателя от курса"""

        enrollment = self.repository.get_enrollment(listener_id, course_id)
        if enrollment is None:
            raise ValueError(f"Listener with id={listener_id} is not enrolled in course with id={course_id}")
        return self.repository.edit_record(enrollment.id, {"status": "CANCELLED"})
