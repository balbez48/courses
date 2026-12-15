from db.Database import Database

from app.course.postgres import AuditRepository as AuditCourse, Record as CourseRecord
from app.course.repository import LoggingCourseRepository

from app.course_lesson.postgres import AuditRepository as AuditLesson, Record as LessonRecord
from app.course_lesson.repository import LoggingLessonRepository

from app.course.facade import CourseManagementFacade
from app.course.service import CourseService

def build_course_service(conn, user_id: int) -> CourseService:
    course_repo = LoggingCourseRepository(CourseRecord(conn), AuditCourse(conn))
    lesson_repo = LoggingLessonRepository(LessonRecord(conn), AuditLesson(conn))

    facade = CourseManagementFacade(course_repo, lesson_repo, enrollment_client=None)
    return CourseService(facade, course_repo)