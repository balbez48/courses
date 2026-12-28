from abc import abstractmethod, ABC
import requests


class CourseServiceError(Exception):
    """course-service недоступен или вернул неверный ответ."""


class CourseNotFoundError(CourseServiceError):
    """Запрошенный курс не найден в course-service."""


class CourseClient(ABC):
    @abstractmethod
    def _get(self, path: str, params: dict | None = None):
        """Выполняет GET-запрос к course-service"""

    @abstractmethod
    def get_course(self, course_id: int) -> dict:
        """Получает максимальную вместимость курса"""  


class CourseAdapter(CourseClient):
    def __init__(self, base_url: str, token: str,  timeout: float = 3.0):
        self._url = base_url.rstrip('/')
        self._token = token
        self._timeout = timeout

    def _get(self, path: str, params: dict | None = None):
        try:
            resp = requests.get(
                f"{self._url}{path}",
                params=params,
                timeout=self._timeout,
                headers={"Authorization": f"Bearer {self._token}"},
            )
            if resp.status_code == 404:
                raise CourseNotFoundError(path)
            resp.raise_for_status()
            return resp.json()
        except CourseNotFoundError:
            raise
        except (requests.RequestException, ValueError) as e:
            raise CourseServiceError(f"course-service: {e}") from e

    def get_course(self, course_id: int) -> dict:
        data = self._get(f'/course/{course_id}')
        try:
            return data
        except (KeyError, TypeError, ValueError) as e:
            raise CourseServiceError(f'Неверный формат ответа: {data!r}') from e

        