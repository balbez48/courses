"""
Unit-тесты HTTP-слоя (app/api.py).

Проверяем только то, за что отвечает api.py:
  - маршруты и методы существуют и отдают результат сервиса;
  - тело запроса валидируется (неверные данные -> 422, сервис не вызывается);
  - ошибки сервиса превращаются в нужные HTTP-коды (404, 503);
  - зависимость get_service возвращает соединение в пул.

Настоящий CourseService и БД не нужны: зависимость get_service подменяется
автомоком через app.dependency_overrides. TestClient вызывает приложение
без запуска сервера.
"""
from unittest.mock import MagicMock, create_autospec, patch

import pytest
from fastapi.testclient import TestClient

# api.py на уровне модуля делает db = Database(), а это подключение к Postgres.
# Подменяем класс Database на мок ДО импорта, чтобы тесты шли без базы.
with patch("db.Database.Database"):
    from app import api

from app.course.enrollment_client import EnrollmentServiceError
from app.course.service import CourseService

# Корректное тело запроса для создания/редактирования курса
VALID_COURSE = {
    "name": "Python",
    "description": "Basics",
    "hours": 40,
    "creator": "Ivanov",
    "max_capacity": 20,
    "lessons": [{"order_num": 1, "title": "Intro", "resource": "http://video"}],
}


# Фейковый CourseService: возвращает то, что мы зададим в тесте
@pytest.fixture
def service():
    return create_autospec(CourseService, instance=True)


# HTTP-клиент, в котором настоящий сервис заменён на фейковый
@pytest.fixture
def client(service):
    api.app.dependency_overrides[api.get_service] = lambda: service
    yield TestClient(api.app)
    api.app.dependency_overrides.clear()  # после теста возвращаем приложение в исходное состояние


# ---------- POST /courses ----------

# Создание курса: 200 и ответ сервиса возвращается клиенту как есть
def test_create_course_returns_service_result(client, service):
    service.add_course.return_value = {"course_id": 1, "status": "created", "lessons_count": 1}

    response = client.post("/courses", json=VALID_COURSE)

    assert response.status_code == 200
    assert response.json() == {"course_id": 1, "status": "created", "lessons_count": 1}


# JSON из запроса разбирается в модель CourseCreateData, и она попадает в сервис
def test_create_course_parses_body_into_model(client, service):
    service.add_course.return_value = {}

    client.post("/courses", json=VALID_COURSE)

    data = service.add_course.call_args.args[0]
    assert (data.name, data.hours, data.creator, data.max_capacity) == ("Python", 40, "Ivanov", 20)
    assert data.lessons[0].title == "Intro"
    assert data.lessons[0].homework is None  # необязательное поле


# Поле lessons необязательное: курс без уроков создаётся
def test_create_course_without_lessons_is_allowed(client, service):
    service.add_course.return_value = {}
    body = {k: v for k, v in VALID_COURSE.items() if k != "lessons"}

    assert client.post("/courses", json=body).status_code == 200
    assert service.add_course.call_args.args[0].lessons == []


# Без любого обязательного поля (name, hours, creator, max_capacity) ответ 422, сервис не вызывается
@pytest.mark.parametrize("missing", ["name", "hours", "creator", "max_capacity"])
def test_create_course_missing_required_field_returns_422(client, service, missing):
    body = {k: v for k, v in VALID_COURSE.items() if k != missing}

    response = client.post("/courses", json=body)

    assert response.status_code == 422
    service.add_course.assert_not_called()


# Поле неверного типа (hours текстом вместо числа): 422, сервис не вызывается
def test_create_course_wrong_type_returns_422(client, service):
    response = client.post("/courses", json={**VALID_COURSE, "hours": "много"})

    assert response.status_code == 422
    service.add_course.assert_not_called()


# ---------- GET /courses ----------

# Список курсов: 200 и данные сервиса в теле ответа
def test_list_courses_returns_service_list(client, service):
    service.get_all_courses.return_value = [{"id": 1, "name_course": "Python"}]

    response = client.get("/courses")

    assert response.status_code == 200
    assert response.json() == [{"id": 1, "name_course": "Python"}]


# Курсов нет: возвращается пустой список
def test_list_courses_empty(client, service):
    service.get_all_courses.return_value = []

    assert client.get("/courses").json() == []


# ---------- PUT /courses/{id} ----------

# id курса берётся из адреса и передаётся в сервис первым аргументом
def test_edit_course_passes_id_from_url(client, service):
    service.edit_course.return_value = {"id": 5}

    response = client.put("/courses/5", json=VALID_COURSE)

    assert response.status_code == 200
    assert service.edit_course.call_args.args[0] == 5


# id не число (/courses/abc): 422, сервис не вызывается
def test_edit_course_invalid_id_returns_422(client, service):
    assert client.put("/courses/abc", json=VALID_COURSE).status_code == 422
    service.edit_course.assert_not_called()


# Тело неполное (только name): 422, сервис не вызывается
def test_edit_course_invalid_body_returns_422(client, service):
    assert client.put("/courses/5", json={"name": "only name"}).status_code == 422
    service.edit_course.assert_not_called()


# Известный баг PUT. Тест с настоящим репозиторием и фейковой БД сейчас падает:
# api передаёт модель CourseCreateData, а репозиторий ждёт dict и вызывает data.items().
# После исправления тест начнёт проходить, и маркер xfail нужно убрать.
@pytest.mark.xfail(strict=True, reason=(
    "Известный баг: api передаёт в сервис pydantic-модель CourseCreateData, "
    "а Record.edit_record ждёт dict и вызывает data.items() -> AttributeError (HTTP 500)."
))
def test_edit_course_with_real_repository_works():
    from app.course.postgres import Record

    conn = MagicMock()
    conn.cursor.return_value.fetchone.return_value = (5, "Python", "Basics", 40, "Ivanov", 20)
    api.app.dependency_overrides[api.get_service] = lambda: CourseService(MagicMock(), Record(conn))
    try:
        response = TestClient(api.app).put("/courses/5", json=VALID_COURSE)
    finally:
        api.app.dependency_overrides.clear()

    assert response.status_code == 200


# ---------- DELETE /courses/{id} ----------

# Успешное удаление: 200, true в ответе, в сервис ушёл правильный id
def test_delete_course_success(client, service):
    service.remove_course.return_value = True

    response = client.delete("/courses/3")

    assert response.status_code == 200
    assert response.json() is True
    service.remove_course.assert_called_once_with(3)


# Сервис записей недоступен: клиент получает 503 с понятным сообщением
def test_delete_course_enrollment_service_down_returns_503(client, service):
    service.remove_course.side_effect = EnrollmentServiceError("down")

    response = client.delete("/courses/3")

    assert response.status_code == 503
    assert response.json() == {"detail": "Сервис записей недоступен"}


# id не число (/courses/abc): 422, удаление не выполняется
def test_delete_course_invalid_id_returns_422(client, service):
    assert client.delete("/courses/abc").status_code == 422
    service.remove_course.assert_not_called()


# ---------- GET /courses/{course_id} ----------

# Курс найден: 200 и его данные, в сервис ушёл правильный id
def test_course_details_found(client, service):
    service.get_course_details.return_value = {"id": 1, "name_course": "Python"}

    response = client.get("/courses/1")

    assert response.status_code == 200
    assert response.json() == {"id": 1, "name_course": "Python"}
    service.get_course_details.assert_called_once_with(1)


# Курса нет (LookupError из сервиса): клиент получает 404 «Курс не найден»
def test_course_details_not_found_returns_404(client, service):
    service.get_course_details.side_effect = LookupError("no such course")

    response = client.get("/courses/999")

    assert response.status_code == 404
    assert response.json() == {"detail": "Курс не найден"}


# id не число (/courses/abc): 422, сервис не вызывается
def test_course_details_invalid_id_returns_422(client, service):
    assert client.get("/courses/abc").status_code == 422
    service.get_course_details.assert_not_called()


# ---------- get_service (работа с пулом соединений) ----------

# get_service берёт соединение из пула, строит сервис, а после запроса возвращает соединение
def test_get_service_builds_service_and_returns_connection_to_pool():
    conn = object()
    with patch.object(api, "db") as db, patch.object(api, "build_course_service") as build:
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
    with patch.object(api, "db") as db, patch.object(api, "build_course_service"):
        db._pool.getconn.return_value = conn

        gen = api.get_service()
        next(gen)
        with pytest.raises(RuntimeError):
            gen.throw(RuntimeError("handler failed"))

        db._pool.putconn.assert_called_once_with(conn)