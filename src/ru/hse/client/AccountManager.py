from collections import deque
from threading import Lock
from typing import Optional

from ru.hse.Account import Account
from ru.hse.IAccountDataSource import IAccountDataSource
from ru.hse.IAuthorizationSource import IAuthorizationSource
from ru.hse.OperationException import OperationException
from ru.hse.OperationResponse import OperationResponse as Response


class AccountManager:
    def __init__(
        self,
        serv: Optional[IAuthorizationSource],
        server_accounts_data: Optional[IAccountDataSource],
    ):
        self.server_auth_data: Optional[IAuthorizationSource] = None
        self.server_accounts_data: Optional[IAccountDataSource] = None
        self.exceptions_list: deque[OperationException] = deque()
        self.accounts_lock = Lock()
        self.exceptions_lock = Lock()
        self.active_accounts: dict[str, Account] = {}
        self.init(serv, server_accounts_data)

    @staticmethod
    def get_encoded_password(password: Optional[str] = None) -> Optional[str]:
        return f"encoded_{password}" if password else None

    def init(
        self,
        auth_source: Optional[IAuthorizationSource],
        data_source: Optional[IAccountDataSource],
    ) -> None:
        if self.server_auth_data or self.server_accounts_data:
            raise OperationException(Response(Response.ALREADY_INITIATED))
        if not auth_source or not data_source:
            raise OperationException(Response(Response.NULL_ARGUMENT))
        self.server_auth_data = auth_source
        self.server_accounts_data = data_source

    def register(
        self, login: Optional[str], password: Optional[str]
    ) -> Optional[Account]:
        if not login or not password:
            self.register_exception(
                OperationException(Response(Response.NULL_ARGUMENT))
            )
            return None

        with self.accounts_lock:
            if login in self.active_accounts:
                self.register_exception(
                    OperationException(Response(Response.ALREADY_INITIATED))
                )
                return None

            response = self.call_register(login, self.get_encoded_password(password))
            return self._save_account(
                login,
                response,
                (
                    Response.CONNECTION_ERROR,
                    Response.UNDEFINED_ERROR,
                    Response.INCORRECT_RESPONSE,
                    Response.ALREADY_LOGGED,
                ),
            )

    def login(self, login: Optional[str], password: Optional[str]) -> Optional[Account]:
        if not login or not password:
            self.register_exception(
                OperationException(Response(Response.NULL_ARGUMENT))
            )
            return None

        with self.accounts_lock:
            active_account = self.active_accounts.get(login)
            if active_account is not None:
                self.register_exception(
                    OperationException(
                        Response(Response.ALREADY_LOGGED, active_account.active_session)
                    )
                )
                return None

            response = self.call_login(login, self.get_encoded_password(password))
            return self._save_account(
                login,
                response,
                (
                    Response.CONNECTION_ERROR,
                    Response.UNDEFINED_ERROR,
                    Response.NO_USER_INCORRECT_PASSWORD,
                    Response.INCORRECT_RESPONSE,
                    Response.ALREADY_LOGGED,
                ),
            )

    def _save_account(
        self, login: str, response: Response, error_codes: tuple[int, ...]
    ) -> Optional[Account]:
        if response.code == Response.SUCCEED and isinstance(response.body, Account):
            self.active_accounts[login] = response.body
            return response.body

        if response.code not in error_codes:
            response = Response(Response.INCORRECT_RESPONSE, response)
        self.register_exception(OperationException(response))
        return None

    def _session_response(self, login: str, response: Response) -> Response:
        session = response.body
        if not isinstance(session, int):
            return Response(Response.INCORRECT_RESPONSE, response)
        account = Account(login)
        account.active_session = session
        account.init_data_storage(self.server_accounts_data)
        return Response(Response.SUCCEED, account)

    def call_register(self, login: str, password: Optional[str]) -> Response:
        auth_source = self.server_auth_data
        if auth_source is None:
            return Response.CONNECTION_ERROR_RESPONSE
        if password is None:
            return Response(Response.NULL_ARGUMENT)

        response = auth_source.register(login, password)
        if response.code == Response.SUCCEED:
            return self._session_response(login, response)
        if response.code in (
            Response.CONNECTION_ERROR,
            Response.UNDEFINED_ERROR,
            Response.ALREADY_INITIATED,
        ):
            return response
        return Response(Response.INCORRECT_RESPONSE, response)

    def call_login(self, login: str, password: Optional[str]) -> Response:
        auth_source = self.server_auth_data
        if auth_source is None:
            return Response.CONNECTION_ERROR_RESPONSE
        if password is None:
            return Response(Response.NULL_ARGUMENT)

        response = auth_source.login(login, password)
        if response.code == Response.SUCCEED:
            return self._session_response(login, response)
        if response.code in (
            Response.CONNECTION_ERROR,
            Response.UNDEFINED_ERROR,
            Response.NO_USER_INCORRECT_PASSWORD,
            Response.ALREADY_LOGGED,
        ):
            return response
        return Response(Response.INCORRECT_RESPONSE, response)

    def call_logout(self, account: Account) -> Response:
        auth_source = self.server_auth_data
        if auth_source is None:
            return Response.CONNECTION_ERROR_RESPONSE

        session = account.get_active_session()
        if session is None:
            return Response(Response.NOT_LOGGED)
        response = auth_source.logout(account.get_login(), session)
        if response.code in (
            Response.SUCCEED,
            Response.CONNECTION_ERROR,
            Response.UNDEFINED_ERROR,
            Response.NOT_LOGGED,
            Response.INCORRECT_SESSION,
        ):
            return response
        return Response(Response.INCORRECT_RESPONSE, response)

    def logout(self, account: Optional[Account]) -> bool:
        if account is None or not account.get_login():
            self.register_exception(
                OperationException(Response(Response.NULL_ARGUMENT))
            )
            return False

        login = account.get_login()
        with self.accounts_lock:
            active_account = self.active_accounts.get(login)
            if active_account is None:
                self.register_exception(
                    OperationException(Response(Response.NOT_LOGGED))
                )
                return False
            response = self.call_logout(active_account)
            if response.code == Response.SUCCEED:
                del self.active_accounts[login]
                return True

            self.register_exception(OperationException(response))
            return False

    def register_exception(self, exception: OperationException) -> None:
        with self.exceptions_lock:
            self.exceptions_list.append(exception)

    def get_exceptions(self) -> list[OperationException]:
        with self.exceptions_lock:
            return list(self.exceptions_list)
