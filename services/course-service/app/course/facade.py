from .schemas import LessonData, CourseCreateData, UpdateCourseData, LessonProgress
from .models import BuilderCourse

from app.course_lesson.models import BuilderCourseLesson


class CourseManagementFacade:

    def __init__(self, course_repo, lesson_repo, enrollment_client):
        self.course_repo = course_repo
        self.lesson_repo = lesson_repo
        self.enrollment_client = enrollment_client

    def create_course(self, data: CourseCreateData):
        builder_course = BuilderCourse()
        builder_lesson = BuilderCourseLesson()

        course = (
            builder_course.set_form_data(
                name_course=data.name_course,
                description=data.description,
                hours=data.hours,
                max_capacity=data.max_capacity
            ) 
            .set_creator(creator=data.creator)
            .build()
        )

        saved_course = self.course_repo.add_record(course)

        for num, lesson_data in enumerate(data.lessons, start=1):
            lesson = (
                builder_lesson.set_course_id(saved_course.id)
                .set_form_data(title=lesson_data.title,
                                resource=lesson_data.resource,
                                homework=lesson_data.homework)
                .set_order_num(order_num=num)
                .build()
            )
            self.lesson_repo.add_record(lesson)

        return {
            "course_id": saved_course.id, 
            "status": "created", 
            "lessons_count": len(data.lessons)
        }

    def courses_fulled(self) -> list[dict]:
        """Свободные места по каждому курсу."""
        courses = self.course_repo.get_courses()
        counts = self.enrollment_client.get_active_counts()

        data = []
        for course in courses:
            enrolled = counts.get(course.course_id, 0)
            data.append({
                "course_id": course.course_id,
                "name_course": course.name_course,
                "max_capacity": course.capacity,
                "enrolled": enrolled,
                "free_places": max(course.capacity - enrolled, 0),
            })
        return data



    def delete_course_safely(self, course_id: int) -> dict:
        """
        Безопасное удаление курса по правилам ТЗ:
        Проверяет, есть ли активные слушатели (ENROLLED, IN_PROGRESS).
        Если есть — блокирует удаление. Если нет — удаляет курс и его уроки.
        """

        active_enrollments = self.enrollment_client.get_active_count(course_id)
        
        if active_enrollments > 0:
            return {"course_id": course_id, "course_deleted" : False}

        self.course_repo.remove_record(course_id)
        return {"course_id": course_id, "course_deleted" : True}