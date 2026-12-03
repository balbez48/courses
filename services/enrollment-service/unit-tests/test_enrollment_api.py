"""
Unit-тесты HTTP-слоя enrollment-service (app/api.py).

Проверяем только то, за что отвечает api.py:
  - маршруты отдают результат сервиса;
  - id из адреса и параметры запроса разбираются и передаются в сервис;
  - неверные параметры -> 422, сервис не вызывается;
  - CourseNotFoundError превращается в 404;
  - зависимость get_service возвращает соединение в пул.

Настоящий EnrollmentService и БД не нужны: get_service подменяется автомоком
через app.dependency_overrides. TestClient вызывает приложение без запуска сервера.
"""
from unittest.mock import create_autospec, patch

import pytest
from fastapi.testclient import TestClient

# api.py на уровне модуля делает db = Database(), а это подключение к Postgres.
# Подменяем класс Database на мок ДО импорта, чтобы тесты шли без базы.
with patch("db.Database.Database"):
    from app import api

from app.enrollment.clients.course_client import CourseNotFoundError
from app.enrollment.models import Enrollment
from app.enrollment.service import EnrollmentService


# Фейковый EnrollmentService: возвращает то, что мы зададим в тесте
@pytest.fixture
def service():
    return create_autospec(EnrollmentService, instance=True)


# HTTP-клиент, в котором настоящий сервис заменён на фейковый
@pytest.fixture
def client(service):
    api.app.dependency_overrides[api.get_service] = lambda: service
    yield TestClient(api.app)
    api.app.dependency_overrides.clear()  # после теста возвращаем приложение в исходное состояние


# ---------- GET /enrollments/active-count ----------

# Известный баг: api вызывает .len() у числа (у int такого метода нет), поэтому сейчас ответ 500.
# Ожидаемое поведение: {"count": <число слушателей>}. Именно этот эндпоинт вызывает course-service
# при удалении курса. Исправление: {"count": service.get_listeners_by_course(course_id)}.
# После исправления тест начнёт проходить, и маркер xfail нужно убрать.
@pytest.mark.xfail(strict=True, reason=(
    "Известный баг: api вызывает .len() у int (service.get_listeners_by_course возвращает число) "
    "-> AttributeError, HTTP 500."
))
def test_active_count_returns_count(client, service):
    service.get_listeners_by_course.return_value = 3

    response = client.get("/enrollments/active-count", params={"course_id": 7})

    assert response.status_code == 200
    assert response.json() == {"count": 3}
    service.get_listeners_by_course.assert_called_once_with(7)


# Без параметра course_id: 422, сервис не вызывается
def test_active_count_requires_course_id(client, service):
    assert client.get("/enrollments/active-count").status_code == 422
    service.get_listeners_by_course.assert_not_called()


# course_id не число: 422, сервис не вызывается
def test_active_count_invalid_course_id_returns_422(client, service):
    assert client.get("/enrollments/active-count", params={"course_id": "abc"}).status_code == 422
    service.get_listeners_by_course.assert_not_called()


# ---------- POST /enrollment/enroll/{listener_id}-{course_id} ----------

# Запись на курс: 200, в ответе данные созданной записи (объект Enrollment превращается в JSON)
def test_enroll_returns_created_enrollment(client, service):
    service.enroll_listener.return_value = Enrollment(id=1, listener_id=3, course_id=7, status="ENROLLED")

    response = client.post("/enrollment/enroll/3-7")

    assert response.status_code == 200
    body = response.json()
    assert (body["id"], body["listener_id"], body["course_id"], body["status"]) == (1, 3, 7, "ENROLLED")


# Из адреса /enroll/3-7 берутся два разных числа: listener_id=3 и course_id=7 (порядок важен)
def test_enroll_passes_listener_id_and_course_id_in_right_order(client, service):
    service.enroll_listener.return_value = {}

    client.post("/enrollment/enroll/3-7")

    service.enroll_listener.assert_called_once_with(3, 7)


# Курс не найден (CourseNotFoundError): клиент получает 404 «Курс не найден»
def test_enroll_course_not_found_returns_404(client, service):
    service.enroll_listener.side_effect = CourseNotFoundError("no such course")

    response = client.post("/enrollment/enroll/3-999")

    assert response.status_code == 404
    assert response.json() == {"detail": "Курс не найден"}


# id в адресе не числа: 422, запись не создаётся
def test_enroll_invalid_ids_return_422(client, service):
    assert client.post("/enrollment/enroll/abc-7").status_code == 422
    service.enroll_listener.assert_not_called()


# ---------- GET /enrollment/courses/{listener_id} ----------

# Курсы слушателя: 200 и список его записей (объекты Enrollment превращаются в JSON)
def test_courses_for_listener_returns_enrollments(client, service):
    service.get_courses_for_listener.return_value = [
        Enrollment(id=1, listener_id=3, course_id=7, status="ENROLLED"),
        Enrollment(id=2, listener_id=3, course_id=8, status="CANCELLED"),
    ]

    response = client.get("/enrollment/courses/3")

    assert response.status_code == 200
    assert [(e["course_id"], e["status"]) for e in response.json()] == [(7, "ENROLLED"), (8, "CANCELLED")]
    service.get_courses_for_listener.assert_called_once_with(3)


# У слушателя нет записей: пустой список
def test_courses_for_listener_empty(client, service):
    service.get_courses_for_listener.return_value = []

    assert client.get("/enrollment/courses/3").json() == []


# listener_id не число: 422, сервис не вызывается
def test_courses_for_listener_invalid_id_returns_422(client, service):
    assert client.get("/enrollment/courses/abc").status_code == 422
    service.get_courses_for_listener.assert_not_called()


# ---------- PUT /enrollment/unenroll/{listener_id}-{course_id} ----------

# Отписка: 200, ответ сервиса возвращается клиенту, id передаются в правильном порядке
def test_unenroll_returns_updated_enrollment(client, service):
    service.unenroll_listener.return_value = Enrollment(id=1, listener_id=3, course_id=7, status="CANCELLED")

    response = client.put("/enrollment/unenroll/3-7")

    assert response.status_code == 200
    assert response.json()["status"] == "CANCELLED"
    service.unenroll_listener.assert_called_once_with(3, 7)


# id в адресе не числа: 422, отписка не выполняется
def test_unenroll_invalid_ids_return_422(client, service):
    assert client.put("/enrollment/unenroll/abc-7").status_code == 422
    service.unenroll_listener.assert_not_called()


# ---------- GET /enrollment/journal ----------

# Журнал действий: 200 и записи журнала в теле ответа
def test_journal_returns_service_result(client, service):
    service.check_journal.return_value = [[1, 1, "CREATE", "ENROLLMENT", 5]]

    response = client.get("/enrollment/journal")

    assert response.status_code == 200
    assert response.json() == [[1, 1, "CREATE", "ENROLLMENT", 5]]


# Журнал пуст: пустой список
def test_journal_empty(client, service):
    service.check_journal.return_value = []

    assert client.get("/enrollment/journal").json() == []


# ---------- get_service (работа с пулом соединений) ----------

# get_service берёт соединение из пула, строит сервис, а после запроса возвращает соединение
def test_get_service_builds_service_and_returns_connection_to_pool():
    conn = object()
    with patch.object(api, "db") as db, patch.object(api, "build_enrollment_service") as build:
        db._pool.getconn.return_value = conn

        gen = api.get_service()
        svc = next(gen)

        assert svc is build.return_value
        build.assert_called_once_with(conn, user_id=1)
        db._pool.putconn.assert_not_called()  # пока запрос обрабатывается, соединение занято

        gen.close()  # FastAPI делает это после ответа
        db._pool.putconn.assert_called_once_with(conn)


# Если обработчик упал, соединение всё равно возвращается в пул (иначе пул исчерпается)
def test_get_service_returns_connection_even_if_request_fails():
    conn = object()
    with patch.object(api, "db") as db, patch.object(api, "build_enrollment_service"):
        db._pool.getconn.return_value = conn

        gen = api.get_service()
        next(gen)
        with pytest.raises(RuntimeError):
            gen.throw(RuntimeError("handler failed"))

        db._pool.putconn.assert_called_once_with(conn)
