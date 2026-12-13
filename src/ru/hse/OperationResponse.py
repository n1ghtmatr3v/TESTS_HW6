import base64
from typing import ClassVar

from javaobj import JavaClass, JavaObject, dumps, loads


_JAVA_WRAPPERS: dict[type[object], tuple[str, int, str]] = {
    bool: ("java.lang.Boolean", -3665804199014368530, "Z"),
    int: ("java.lang.Long", 4290774380558885855, "J"),
    float: ("java.lang.Double", -9172774392245257468, "D"),
}


class OperationResponse:
    SUCCEED = 0
    ALREADY_LOGGED = 1
    NOT_LOGGED = 2
    NO_USER_INCORRECT_PASSWORD = 3
    INCORRECT_RESPONSE = 4
    UNDEFINED_ERROR = 5
    INCORRECT_SESSION = 6
    NO_MONEY = 7
    ENCODING_ERROR = 8
    ALREADY_INITIATED = 9
    NULL_ARGUMENT = 10
    CONNECTION_ERROR = 11

    NOT_LOGGED_RESPONSE: ClassVar["OperationResponse"]
    INCORRECT_SESSION_RESPONSE: ClassVar["OperationResponse"]
    CONNECTION_ERROR_RESPONSE: ClassVar["OperationResponse"]

    def __init__(self, code: int, body: object = None):
        self.code = code
        self.body = body

    def to_result_string(self) -> str:
        body = self.body
        if body is None:
            return str(self.code)
        if isinstance(body, OperationResponse):
            return f"{self.code}|3|{body.to_result_string()}"
        if isinstance(body, str):
            return f"{self.code}|1|{body}"
        return f"{self.code}|2|{self._response_to_string(body)}"

    @classmethod
    def from_string(cls, string: str) -> "OperationResponse":
        try:
            code, separator, rest = string.partition("|")
            if separator:
                mode, body_separator, body = rest.partition("|")
                if body_separator:
                    return cls(int(code), cls._parse_body(int(mode), body))
            elif int(code) >= 0:
                return cls(int(code))
        except (ValueError, RuntimeError):
            return cls(cls.UNDEFINED_ERROR, string)

        return cls(cls.UNDEFINED_ERROR, string)

    @classmethod
    def _parse_body(cls, mode: int, body: str) -> object:
        if mode == 1:
            return body
        if mode == 2:
            return cls._response_from_string(body)
        if mode == 3:
            return cls.from_string(body)
        raise ValueError(f"Unknown response mode: {mode}")

    @classmethod
    def code_to_error_message(cls, code: int) -> str:
        messages = {
            cls.SUCCEED: "SUCCEED",
            cls.ALREADY_LOGGED: "ALREADY LOGGED OR REGISTERED",
            cls.NOT_LOGGED: "NOT LOGGED",
            cls.NO_USER_INCORRECT_PASSWORD: "INCORRECT PASSWORD OR NO SUCH USER",
            cls.INCORRECT_RESPONSE: "INCORRECT RESPONCE",
            cls.UNDEFINED_ERROR: "UNDEFINED ERROR",
            cls.INCORRECT_SESSION: "INCORRECT SESSION NUMBER",
            cls.NO_MONEY: "NOT ENOUGH MONEYS ON BALANCE",
            cls.ENCODING_ERROR: "ENCODING CANNOT BE MADE",
            cls.ALREADY_INITIATED: "ACCOUNT WAS ALREADY INITIATED",
            cls.NULL_ARGUMENT: "Null argument is prohibited",
            cls.CONNECTION_ERROR: "No connection to server",
        }
        return messages.get(code, f"CODE_{code}")

    def __str__(self) -> str:
        message = self.code_to_error_message(self.code)
        if self.body is not None:
            return f"{message}[{self.body}]"
        return message

    @staticmethod
    def _response_to_string(value: object) -> str:
        try:
            name, serial_uid, field_type = _JAVA_WRAPPERS[type(value)]
            descriptor = JavaClass()
            descriptor.name = name
            descriptor.serialVersionUID = serial_uid
            descriptor.flags = 2
            descriptor.fields_names = ["value"]
            descriptor.fields_types = [field_type]

            if field_type != "Z":
                number = JavaClass()
                number.name = "java.lang.Number"
                number.serialVersionUID = -8742448824652078965
                number.flags = 2
                descriptor.superclass = number

            wrapper = JavaObject()
            wrapper.classdesc = descriptor
            setattr(wrapper, "value", value)
            return base64.b64encode(dumps(wrapper)).decode("ascii")
        except Exception as exc:
            raise RuntimeError(f"Serialization error: {exc}") from exc

    @staticmethod
    def _response_from_string(string: str) -> object:
        try:
            data = base64.b64decode(string, validate=True)
            return getattr(loads(data), "value")
        except Exception as exc:
            raise RuntimeError(f"Deserialization error: {exc}") from exc


OperationResponse.NOT_LOGGED_RESPONSE = OperationResponse(OperationResponse.NOT_LOGGED)
OperationResponse.INCORRECT_SESSION_RESPONSE = OperationResponse(
    OperationResponse.INCORRECT_SESSION
)
OperationResponse.CONNECTION_ERROR_RESPONSE = OperationResponse(
    OperationResponse.CONNECTION_ERROR
)
