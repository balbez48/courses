from .models import Course
from .repository import CourseRepository
from .course_facade import CourseCreateData

from psycopg2 import Error

class Record(CourseRepository): 
    def __init__(self, connect):
        self._conn = connect

    def course_details(self, course_id: int) -> Course:
        cur = self._conn.cursor()
        try:
            cur.execute(
                "SELECT id, name_course, description, hours, creator, max_capacity "
                "FROM courses WHERE id = %s",
                (course_id,),
            )
            row = cur.fetchone()
            self._conn.commit()
        except Error:
            self._conn.rollback()
            raise
        finally:
            cur.close()

        if row is None:
            raise LookupError(f"(course) id={course_id} не найден")
        return Course(*row)

    def get_courses(self) -> list[dict]:
        with self._conn.cursor() as cur:
            cur.execute("SELECT * FROM courses")
            columns = [d[0] for d in cur.description]
            return [dict(zip(columns, row)) for row in cur]

    def courses_filled(self) -> list[dict]:
        with self._conn.cursor() as cur:
            cur.execute(
                """
                SELECT id, name_course, description, hours, creator, max_capacity
                FROM courses
                ORDER BY max_capacity DESC, id
                """
            )
            columns = [d[0] for d in cur.description]
            return [dict(zip(columns, row)) for row in cur]

    def add_record(self, course: Course) -> Course:
        cur = self._conn.cursor()
        try:
            cur.execute(
                """
                INSERT INTO courses (name_course, description, hours, creator, max_capacity)
                VALUES (%s, %s, %s, %s, %s)
                RETURNING id, name_course, description, hours, creator, max_capacity
                """,
                (course.name_course, course.description,
                 course.hours, course.creator, course.max_capacity),
            )
            
            row = cur.fetchone()
            self._conn.commit()
            
            course.id = row[0]
            return course
        
        except Error as e:
            self._conn.rollback()
            raise

        finally:
            cur.close()
    
    def remove_record(self, id) -> bool:
        cur = self._conn.cursor()
        try: 
            cur.execute(
                """
                DELETE FROM courses WHERE id = %s
                """,
                (id,),
            )

            cur_rows = cur.rowcount
            self._conn.commit()
            return cur_rows > 0
        
        except Error as e:
            self._conn.rollback()
            print(f"Ошибка удаления курса id={id}: {e}")
            return False
        
        finally:
            cur.close()

    def edit_record(self, id: int, data: CourseCreateData) -> Course: #нужно на этапе сервиса делать проверку через класс с моделью данных и передавать их. импорты почистить.
        values = data.model_dump(exclude_unset=True)
        allowed = {"name_course", "description", "hours", "max_capacity", "creator"}
        fields = {k: v for k, v in values.items() if k in allowed}

        if not fields:
            raise ValueError("Нет полей для изменения")

        cur = self._conn.cursor()
        try:
            sets = ", ".join(f"{k} = %s" for k in fields)
            cur.execute(
                f"UPDATE courses SET {sets} WHERE id = %s "
                "RETURNING id, name_course, description, hours, creator, max_capacity",
                (*fields.values(), id),
            )
            row = cur.fetchone()
            if row is None:
                raise LookupError(f"(course) id={id} не найден")

            self._conn.commit()
            return Course(*row)
        except Exception:
            self._conn.rollback()
            raise
        finally:
            cur.close()