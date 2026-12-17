from abc import abstractmethod, ABC
import requests


class UserServiceError(Exception):
    """user-service недоступен или вернул неверный ответ."""


class UserClient(ABC):
    @abstractmethod
    def get_user_by_id(self, user_id: int):
        """"""


class UserAdapter(UserClient):
    def __init__(self, base_url: str, timeout: float = 3.0):
        self._url = base_url.rstrip('/')
        self._timeout = timeout

    def _get(self, path: str, params: dict | None = None):
        try:
            resp = requests.get(f"{self._url}{path}", params=params, timeout=self._timeout)
            resp.raise_for_status()
            return resp.json()
        except (requests.RequestException, ValueError) as e:
            raise UserServiceError(f"user-service: {e}") from e


    def get_user_by_id(self, user_id: int):
        data = self._get(f'/user/{user_id}')
        try:
            return data
        except (KeyError, TypeError, ValueError) as e:
            raise UserServiceError(f'Неверный формат ответа: {data!r}') from e


    

        