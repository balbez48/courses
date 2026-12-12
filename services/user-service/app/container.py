from app.user.repository import LoggingUserRepository
from app.user.service import UserService

from app.user.postgres import Record as UserRecord
from app.user.postgres import AuditRepository

# from .app.clients.course_client import CourseAdapter
# from .app.clients.user_client import UserAdapter


def build_user_service(conn, user_id: int) -> UserService:
    repo = LoggingUserRepository(UserRecord(conn), AuditRepository(conn))
    logging_repo = AuditRepository(conn)
    # course_client = CourseAdapter('http://course_service:8000')
    # user_client = UserAdapter('http://user_service:8000')
    return UserService(repo, logging_repo)