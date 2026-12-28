from app.user.repository import LoggingUserRepository
from app.user.service import UserService

from app.user.postgres import Record as UserRecord
from app.user.postgres import AuditRepository

def build_user_service(conn, user_id: int) -> UserService:
    repo = LoggingUserRepository(UserRecord(conn), AuditRepository(conn))
    logging_repo = AuditRepository(conn)
    return UserService(repo, logging_repo)