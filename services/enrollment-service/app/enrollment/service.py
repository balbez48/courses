from .models import BuilderEnrollment

class EnrollmentService:
    def __init__(self, repository, log_repository, course_client, user_client):
        self.repository = repository
        self.log_repository = log_repository
        self.course_client = course_client
        self.user_client = user_client

    def check_journal(self):
        """Получить все записи в журнале"""
        return self.log_repository.get_all_records()

    def enroll_listener(self, listener_id, course_id):
        """Запись слушателя на курс"""

        # Существование курса
        availability_course = self.course_client.check_course(course_id)
        if availability_course is None:
            raise ValueError(f"Course with id={course_id} does not exist")

        # Существование пользователя
        availability_user = self.user_client.get_user_by_id(listener_id)
        if availability_user is None:
            raise ValueError(f"User with id={course_id} does not exist")

        # Есть ли место на курсе 
        max_capacity = self.course_client.get_max_capacity(course_id)
        active_listeners_count = self.repository.get_listeners_by_course(course_id)
        if active_listeners_count >= max_capacity:
            raise ValueError(f"Course with id={course_id} reached maximum capacity ({max_capacity})")

        builder = BuilderEnrollment()
        enrollment = (builder
                      .set_enrollment_id(listener_id)
                      .set_listener_id(listener_id)
                      .set_course_id(course_id)
                      .set_form_data(enrollment_date="2024-01-01", finish_date=None, status="ENROLLED")
                      .build()
                      )

        return self.repository.add_record(enrollment)

    # Метод будет дописан, когда будет готов сервис с пользователями и ролями. Пока что оставлю заглушку
    def get_listeners_by_course(self, course_id):
        """Получить список слушателей на указанном курсе"""
        # Сначала проверяем может ли пользователь сделать такой запрос (роль, авторизация)
        
        # У EnrollmentService получаем список слушателей на курсе, состящий из ID
        # Делаем запрос к UserService, чтобы получить данные о пользователях по ID
        # Возвращаем список пользователей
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
