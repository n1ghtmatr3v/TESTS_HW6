import os
import shutil
import time
from pathlib import Path
from subprocess import PIPE, Popen, TimeoutExpired
from uuid import uuid4

import pytest
import requests

from ru.hse.client.Client import Client


_LOCAL_SERVER_URL = "http://127.0.0.1:7000"


def _wait_for_register(process: Popen, timeout_s: float) -> None:
    deadline = time.monotonic() + timeout_s
    url = f"{_LOCAL_SERVER_URL}/register"
    while time.monotonic() < deadline:
        if process.poll() is not None:
            raise RuntimeError(f"Java server exited with status {process.returncode}")

        try:
            reply = requests.post(url, json={"login": "", "password": ""}, timeout=0.3)
            if reply.status_code == 200:
                return
        except (requests.ConnectionError, requests.Timeout):
            time.sleep(0.1)
            continue

        time.sleep(0.1)

    raise RuntimeError(f"The registration route did not respond within {timeout_s}s")


def _stop_server(process: Popen) -> None:
    if process.poll() is None and process.stdin is not None:
        try:
            process.stdin.write("stop\n")
            process.stdin.flush()
        except BrokenPipeError:
            process.poll()

    try:
        process.wait(timeout=5)
    except TimeoutExpired:
        process.terminate()
        try:
            process.wait(timeout=3)
        except TimeoutExpired:
            process.kill()
            process.wait()


class TestServerClientSystem:
    @pytest.fixture(scope="module", autouse=True)
    def server_for_tests(self):
        if os.getenv("SERVER_URL"):
            yield
            return

        project_root = Path(__file__).resolve().parents[4]
        server_dir = project_root / "server"
        jar_path = server_dir / "HomeTask04Java.jar"
        java = shutil.which("java")
        if java is None:
            pytest.fail("Java 17+ is required to run the bundled server")

        with Popen(
            [str(Path(java).resolve()), "-jar", jar_path.name],
            cwd=server_dir,
            stdin=PIPE,
            text=True,
        ) as process:
            try:
                _wait_for_register(process, timeout_s=12)
                yield
            finally:
                _stop_server(process)

    def setup_method(self):
        self.client = Client(os.getenv("SERVER_URL", _LOCAL_SERVER_URL), None)

    def test_client_register_success(self):
        login = f"register_{uuid4().hex}"
        account = self.client.register(login, "somePassword")

        assert account is not None
        assert account.active_session is not None
        self.client.logout(account)

    def test_client_login_success(self):
        login = f"relogin_{uuid4().hex}"
        account = self.client.register(login, "somePassword")
        self.client.logout(account)

        account = self.client.login(login, "somePassword")

        assert account is not None
        assert account.active_session is not None
        self.client.logout(account)
