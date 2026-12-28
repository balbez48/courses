from .repository import UserRepository
from .models import User, BuilderUser
from psycopg2 import Error, errors

class AuditRepository:
    def __init__(self, conn):
        self._conn = conn

    def log_action(self,
                   user_id: int, 
                   action_type: str,
                   entity_name: str, 
                   entity_id: int):
        cur = self._conn.cursor()
        try:
            cur.execute(
                """
                INSERT INTO audit_logs (user_id, action_type, entity_name, entity_id)
                VALUES (%s, %s, %s, %s)
                """,
                (user_id, action_type,entity_name, entity_id)
            )
            self._conn.commit()
        finally:
            cur.close()  

    def get_all_records(self) -> list:
        cur = self._conn.cursor()
        try:
            cur.execute(
                """
                SELECT * FROM audit_logs
                """
            )
            rows = cur.fetchall()
            return rows
        finally:
            cur.close()

class Record(UserRepository): 
    def __init__(self, connect):
        self._conn = connect


    def get_user_by_id(self, user_id: int) -> User | None:
        cur = self._conn.cursor()
        try:
            cur.execute(
                """
                SELECT user_id, name, email, role FROM users WHERE user_id = %s
                """,
                (user_id,)
            )
            row = cur.fetchone()
            if row:
                return User(user_id=row[0], name=row[1], email=row[2], role=row[3])
            return None
        finally:
            cur.close()

    def get_user_by_email(self, email: str) -> User | None:
        cur = self._conn.cursor()
        try:
            cur.execute(
                """
                SELECT user_id, name, email, role FROM users WHERE email = %s
                """,
                (email,)
            )
            row = cur.fetchone()
            if row:
                return User(user_id=row[0], name=row[1], email=row[2], role=row[3])
            return None
        finally:
            cur.close()

    def get_credentials_by_email(self, email: str) -> User | None:
        cur = self._conn.cursor()
        try:
            cur.execute(
                """
                SELECT user_id, name, email, password_hash, role FROM users WHERE email = %s
                """,
                (email,)
            )
            row = cur.fetchone()
            if row:
                return User(user_id=row[0], name=row[1], email=row[2], password_hash=row[3], role=row[4])
            return None
        finally:
            cur.close()


    def create_user(self, user: User) -> User:
        cur = self._conn.cursor()
        try:
            cur.execute(
                """
                INSERT INTO users (name, email, password_hash, role) VALUES (%s, %s, %s, %s) RETURNING user_id
                """,
                (user.name, user.email, user.password_hash, user.role)
            )
            user_id = cur.fetchone()[0]
            self._conn.commit()
            return User(user_id=user_id, name=user.name, email=user.email, role=user.role)
        finally:
            cur.close()

    def update_user(self, user: User) -> dict | None:
        cur = self._conn.cursor()
        try:
            cur.execute(
                """
                UPDATE users SET name = %s, email = %s
                WHERE user_id = %s
                RETURNING user_id, name, email
                """,
                (user.name, user.email, user.user_id),
            )
            row = cur.fetchone()
            self._conn.commit()
            if row is None:
                return None
            return {
                "user_id": row[0],
                "updated": True,
                "name": row[1],
                "email": row[2],
            }
        except errors.UniqueViolation:
            self._conn.rollback()
            raise ValueError("Пользователь с таким email уже существует")
        except Exception:
            self._conn.rollback()
            raise
        finally:
            cur.close()

    def change_role(self, user_id: int, role: str) -> dict | None:
        cur = self._conn.cursor()
        try:
            cur.execute(
                """
                UPDATE users SET role = %s
                WHERE user_id = %s
                RETURNING user_id, name, email, role
                """,
                (role, user_id),
            )
            row = cur.fetchone()
            self._conn.commit()
            if row is None:
                return None
            return {
                "user_id": row[0],
                "name": row[1],
                "email": row[2],
                "role": row[3],
            }
        finally:
            cur.close()

    def delete_user(self, user_id: int) -> User | None:
        cur = self._conn.cursor()
        try:
            # Получаем пользователя перед удалением для логирования
            cur.execute(
                """
                SELECT user_id, name, email, role FROM users WHERE user_id = %s
                """,
                (user_id,)
            )
            row = cur.fetchone()
            if not row:
                return None  # Пользователь не найден

            deleted_user = User(user_id=row[0], name=row[1], email=row[2], role=row[3])

            # Удаляем пользователя
            cur.execute(
                """
                DELETE FROM users WHERE user_id = %s
                """,
                (user_id,)
            )
            self._conn.commit()
            return deleted_user
        finally:
            cur.close()

    def get_user_list(self) -> list[User]:
        cur = self._conn.cursor()
        try:
            cur.execute("SELECT user_id, name, email, role FROM users")
            rows = cur.fetchall()
            return [
                User(user_id=row[0], name=row[1], email=row[2], role=row[3])
                for row in rows
            ]
        finally:
            cur.close()