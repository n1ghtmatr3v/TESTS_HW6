from typing import Optional

from ru.hse.IAccountDataSource import IAccountDataSource
from ru.hse.OperationResponse import OperationResponse as Response


class Account:
    def __init__(self, login: str):
        self.storage: Optional[IAccountDataSource] = None
        self.login = login
        self.active_session: Optional[int] = None

    def get_login(self) -> str:
        return self.login

    def get_active_session(self) -> Optional[int]:
        return self.active_session

    def withdraw(self, amount: float) -> Response:
        storage, session = self.storage, self.active_session
        if storage is None:
            return Response.CONNECTION_ERROR_RESPONSE
        if session is None:
            return Response.NOT_LOGGED_RESPONSE

        response = storage.withdraw(self.login, session, amount)
        if response.code == Response.INCORRECT_SESSION:
            return Response.INCORRECT_SESSION_RESPONSE
        return self._balance_response(response, (Response.SUCCEED, Response.NO_MONEY))

    def deposit(self, amount: float) -> Response:
        storage, session = self.storage, self.active_session
        if storage is None:
            return Response.CONNECTION_ERROR_RESPONSE
        if session is None:
            return Response.NOT_LOGGED_RESPONSE

        response = storage.deposit(self.login, session, amount)
        return self._balance_response(response, (Response.SUCCEED,))

    def get_balance(self) -> Response:
        storage, session = self.storage, self.active_session
        if storage is None:
            return Response.CONNECTION_ERROR_RESPONSE
        if session is None:
            return Response.NOT_LOGGED_RESPONSE

        response = storage.get_balance(self.login, session)
        if response.code == Response.INCORRECT_SESSION:
            return Response(Response.INCORRECT_SESSION)
        return self._balance_response(response, (Response.SUCCEED,))

    @staticmethod
    def _balance_response(
        response: Response, balance_codes: tuple[int, ...]
    ) -> Response:
        if response.code == Response.CONNECTION_ERROR:
            return Response.CONNECTION_ERROR_RESPONSE
        if response.code == Response.NOT_LOGGED:
            return Response.NOT_LOGGED_RESPONSE
        if response.code == Response.UNDEFINED_ERROR:
            return response
        if response.code in balance_codes and isinstance(response.body, float):
            return Response(response.code, response.body)
        return Response(Response.INCORRECT_RESPONSE, response)

    def init_data_storage(self, accounts_data: Optional[IAccountDataSource]) -> None:
        self.storage = accounts_data
