from .models import CourseLesson
from .repository import LessonRepository
from psycopg2 import Error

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
                INSERT INTO audit_logs (user_id, action_type,entity_name, entity_id)
                VALUES (%s, %s, %s, %s)
                """,
                (user_id, action_type,entity_name, entity_id)
            )
            self._conn.commit()
        finally:
            cur.close()

class Record(LessonRepository): 
    def __init__(self, connect):
        self._conn = connect

    def get_lessons(self, course_id: int) -> list[dict]:
        cur = self._conn.cursor()
        try:
            cur.execute(
                """
                SELECT lesson_id, course_id, order_num, title, resource, homework
                FROM course_lesson
                WHERE course_id = %s
                ORDER BY order_num
                """,
                (course_id,),
            )
            return [
                {
                    "lesson_id": row[0],
                    "course_id": row[1],
                    "order_num": row[2],
                    "title": row[3],
                    "resource": row[4],
                    "homework": row[5],
                }
                for row in cur.fetchall()
            ]
        except Exception:
            self._conn.rollback()
            raise
        finally:
            cur.close()


    def add_record(self, course_id: int, lesson: CourseLesson) -> dict:
        cur = self._conn.cursor()
        try:
            cur.execute(
                """
                INSERT INTO course_lesson (course_id, order_num, title, resource, homework)
                VALUES (%s, %s, %s, %s, %s)
                RETURNING lesson_id
                """,
                (course_id, lesson.order_num, lesson.title,
                lesson.resource, lesson.homework),
            )
            lesson_id = cur.fetchone()[0]
            self._conn.commit()
            return {"lesson_id": lesson_id,
                    "course_id": course_id,
                    "order_num": lesson.order_num,
                    "title": lesson.title,
                    "resource": lesson.resource,
                    "homework": lesson.homework,
            }
        except Exception:
            self._conn.rollback()
            raise
        finally:
            cur.close()
    
    def remove_record(self, lesson_id) -> bool:
        cur = self._conn.cursor()
        try: 
            cur.execute(
                """
                DELETE FROM course_lesson WHERE lesson_id = %s
                """,
                (lesson_id,),
            )

            cur_rows = cur.rowcount
            self._conn.commit()
            return cur_rows > 0
        
        except Error as e:
            self._conn.rollback()
            print(f"Ошибка удаления lesson_id={lesson_id}: {e}")
            return False
        
        finally:
            cur.close()

    def edit_record(self, lesson_id: int, data: dict) -> CourseLesson:
        fields = {k: v for k, v in data.items() if k in {"order_num", "title", "resource", "homework"}}
        if not fields:
            raise ValueError("Нет полей для изменения")

        cur = self._conn.cursor()
        try:
            sets = ", ".join(f"{k} = %s" for k in fields)
            cur.execute(f"UPDATE course_lesson SET {sets} WHERE lesson_id = %s \
                        RETURNING lesson_id, course_id, order_num, title, resource, homework",
                        (*fields.values(), lesson_id))
            
            row = cur.fetchone()
            if row is None:
                self._conn.rollback()
                raise LookupError(f"lesson_id={lesson_id} не найден")
            
            self._conn.commit()
            return CourseLesson(*row)
        
        except Error as e:
            self._conn.rollback()
            raise

        finally:
            cur.close()