import os
import re
import shutil
import subprocess  # nosec B404
from typing import Optional

import requests

from ru.hse.IAccountDataSource import IAccountDataSource
from ru.hse.IAuthorizationSource import IAuthorizationSource
from ru.hse.OperationResponse import OperationResponse as Response


_HTTP_TIMEOUT = (3.05, 10.0)
_PING_HOST = re.compile(r"[A-Za-z0-9:][A-Za-z0-9.:%-]{0,252}")


class ApiClient(IAccountDataSource, IAuthorizationSource):
    def __init__(self, url: str):
        self.connection_uri = url

    def _post(self, path: str, payload: dict[str, object]) -> Response:
        try:
            response = requests.post(
                f"{self.connection_uri}{path}", json=payload, timeout=_HTTP_TIMEOUT
            )
            response.raise_for_status()
            return Response.from_string(response.text)
        except (requests.ConnectionError, requests.Timeout) as exc:
            return Response(Response.CONNECTION_ERROR, str(exc))
        except requests.RequestException as exc:
            return Response(Response.UNDEFINED_ERROR, str(exc))

    def withdraw(self, login: str, session: int, balance: float) -> Response:
        return self._post(
            "/account/withdraw", {"login": login, "session": session, "amount": balance}
        )

    def deposit(self, login: str, session: int, balance: float) -> Response:
        return self._post(
            "/account/deposit", {"login": login, "session": session, "amount": balance}
        )

    def get_balance(self, login: str, session: int) -> Response:
        return self._post("/account/balance", {"login": login, "session": session})

    def register(self, login: str, password: str) -> Response:
        return self._post("/register", {"login": login, "password": password})

    def login(self, login: str, password: str) -> Response:
        return self._post("/login", {"login": login, "password": password})

    def logout(self, login: str, active_session: int) -> Response:
        return self._post(
            "/account/logout", {"login": login, "session": active_session}
        )

    def ping(self, host: str, retry_count: int) -> bool:
        if _PING_HOST.fullmatch(host) is None:
            return False
        executable: Optional[str] = shutil.which("ping")
        if executable is None:
            return False

        count_flag = "-n" if os.name == "nt" else "-c"
        command = [os.path.abspath(executable), count_flag, "1", host]
        return any(self._ping_once(command) for _ in range(max(1, retry_count)))

    @staticmethod
    def _ping_once(command: list[str]) -> bool:
        try:
            result = subprocess.run(  # nosec B603
                command,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                check=False,
                timeout=5,
            )
        except (OSError, subprocess.TimeoutExpired):
            return False
        return result.returncode == 0
