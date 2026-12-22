from db.Database import Database

from app.course.postgres import AuditRepository as AuditCourse, Record as CourseRecord
from app.course.repository import LoggingCourseRepository

from app.course_lesson.postgres import AuditRepository as AuditLesson, Record as LessonRecord
from app.course_lesson.repository import LoggingLessonRepository

from app.lesson_progress.postgres import AuditRepository as AuditLessonProgress, Record as LessonProgressRecord
from app.lesson_progress.repository import LoggingLessonProgressRepository

from app.course.facade import CourseManagementFacade
from app.course.enrollment_client import EnrollmentAdapter
from app.course.service import CourseService

def build_course_service(conn, user_id: int, token: str) -> CourseService:
    course_repo = LoggingCourseRepository(CourseRecord(conn), AuditCourse(conn))
    lesson_repo = LoggingLessonRepository(LessonRecord(conn), AuditLesson(conn))
    progress_repo = LoggingLessonProgressRepository(LessonProgressRecord(conn), AuditLessonProgress(conn))
    enroll_client = EnrollmentAdapter('http://enrollment_service:8000', token)

    facade = CourseManagementFacade(course_repo, lesson_repo, enroll_client)
    return CourseService(course_repo, lesson_repo, progress_repo, facade)