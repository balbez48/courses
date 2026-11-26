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
    def get_max_capacity(self, course_id: int) -> int:
        """Получает максимальную вместимость курса"""  

    @abstractmethod
    def check_course(self, course_id: int) -> int:
        """Проверяет наличие курса"""


class CourseAdapter(CourseClient):
    def __init__(self, base_url: str, timeout: float = 3.0):
        self._url = base_url.rstrip('/')
        self._timeout = timeout

    def _get(self, path: str, params: dict | None = None):
        try:
            resp = requests.get(f"{self._url}{path}", params=params, timeout=self._timeout, headers={'x-user-id': '1'})
            # данные передаются в строковом виде, поэтому нужно передавать в качестве x-user-id строку, а не число.
            resp.raise_for_status()
            return resp.json()
        except requests.HTTPError as e:
            if e.response is not None and e.response.status_code == 404:
                raise CourseNotFoundError(f"course-service: {e}") from e
            raise CourseServiceError(f"course-service: {e}") from e
        except (requests.RequestException, ValueError) as e:
            raise CourseServiceError(f"course-service: {e}") from e

    def check_course(self, course_id: int) -> int:
        data = self._get(f'/courses/{course_id}')
        if not data:
            return None
        return data.get('id')

    def get_max_capacity(self, course_id: int) -> int:
        data = self._get(f'/courses/{course_id}')
        try:
            return int(data['max_capacity'])
        except (KeyError, TypeError, ValueError) as e:
            raise CourseServiceError(f'Неверный формат ответа: {data!r}') from e

        