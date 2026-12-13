# Static analysis and tests

Python 3.14.10 · Darwin

| Check | Exit code |
| --- | ---: |
| 1. Black | 0 |
| 2. Flake8 | 0 |
| 3. Cognitive complexity | 0 |
| 4. Pyrefly | 0 |
| 5. Vulture | 0 |
| 6. Bandit | 0 |
| 7. Pytest | 1 |

## 1. Black

`black --check --diff scripts/static_analysis.py` · exit 0

````text
All done! ✨ 🍰 ✨
1 file would be left unchanged.
````

`black --check --diff src/ru/__init__.py` · exit 0

````text
All done! ✨ 🍰 ✨
1 file would be left unchanged.
````

`black --check --diff src/ru/hse/Account.py` · exit 0

````text
All done! ✨ 🍰 ✨
1 file would be left unchanged.
````

`black --check --diff src/ru/hse/IAccountDataSource.py` · exit 0

````text
All done! ✨ 🍰 ✨
1 file would be left unchanged.
````

`black --check --diff src/ru/hse/IAuthorizationSource.py` · exit 0

````text
All done! ✨ 🍰 ✨
1 file would be left unchanged.
````

`black --check --diff src/ru/hse/OperationException.py` · exit 0

````text
All done! ✨ 🍰 ✨
1 file would be left unchanged.
````

`black --check --diff src/ru/hse/OperationResponse.py` · exit 0

````text
All done! ✨ 🍰 ✨
1 file would be left unchanged.
````

`black --check --diff src/ru/hse/__init__.py` · exit 0

````text
All done! ✨ 🍰 ✨
1 file would be left unchanged.
````

`black --check --diff src/ru/hse/client/AccountManager.py` · exit 0

````text
All done! ✨ 🍰 ✨
1 file would be left unchanged.
````

`black --check --diff src/ru/hse/client/ApiClient.py` · exit 0

````text
All done! ✨ 🍰 ✨
1 file would be left unchanged.
````

`black --check --diff src/ru/hse/client/Client.py` · exit 0

````text
All done! ✨ 🍰 ✨
1 file would be left unchanged.
````

`black --check --diff src/ru/hse/client/__init__.py` · exit 0

````text
All done! ✨ 🍰 ✨
1 file would be left unchanged.
````

`black --check --diff tests/ru/hse/client/TestServerClientSystem.py` · exit 0

````text
All done! ✨ 🍰 ✨
1 file would be left unchanged.
````

`black --check --diff tests/ru/hse/client/TestServerlessAccountManagerAuth.py` · exit 0

````text
All done! ✨ 🍰 ✨
1 file would be left unchanged.
````

`black --check --diff tests/ru/hse/client/TestServerlessAccountModuleData.py` · exit 0

````text
All done! ✨ 🍰 ✨
1 file would be left unchanged.
````

`black --check --diff tests/ru/hse/client/TestServerlessClientIntegrationAuth.py` · exit 0

````text
All done! ✨ 🍰 ✨
1 file would be left unchanged.
````

`black --check --diff tests/ru/hse/client/TestServerlessClientIntegrationData.py` · exit 0

````text
All done! ✨ 🍰 ✨
1 file would be left unchanged.
````

`black --check --diff vulture_whitelist.py` · exit 0

````text
All done! ✨ 🍰 ✨
1 file would be left unchanged.
````

## 2. Flake8

`flake8 src --extend-ignore=CCR001` · exit 0

````text
(no console output)
````

## 3. Cognitive complexity

`flake8 src --select=CCR001 --max-cognitive-complexity=7` · exit 0

````text
(no console output)
````

## 4. Pyrefly

`pyrefly check --config pyrefly.toml` · exit 0

````text
 INFO Checking project configured at `./pyrefly.toml`
 INFO 0 errors
````

## 5. Vulture

`vulture src vulture_whitelist.py` · exit 0

````text
(no console output)
````

## 6. Bandit

`bandit -r src` · exit 0

````text
[main]	INFO	profile include tests: None
[main]	INFO	profile exclude tests: None
[main]	INFO	cli include tests: None
[main]	INFO	cli exclude tests: None
[main]	INFO	running on Python 3.14.10
Run started:2026-12-13 17:09:39.794024+00:00

Test results:
	No issues identified.

Code scanned:
	Total lines of code: 544
	Total lines skipped (#nosec): 0
	Total potential issues skipped due to specifically being disabled (e.g., #nosec BXXX): 2

Run metrics:
	Total issues (by severity):
		Undefined: 0
		Low: 0
		Medium: 0
		High: 0
	Total issues (by confidence):
		Undefined: 0
		Low: 0
		Medium: 0
		High: 0
Files skipped (0):
````

## 7. Pytest

`python -m pytest -q` · exit 1

````text
EE.....................................................................  [100%]
==================================== ERRORS ====================================
____ ERROR at setup of TestServerClientSystem.test_client_register_success _____

self = <TestServerClientSystem.TestServerClientSystem object at 0x1092070e0>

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
>               _wait_for_register(process, timeout_s=12)

tests/ru/hse/client/TestServerClientSystem.py:77: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

process = <Popen: returncode: 1 args: ['/usr/bin/java', '-jar', 'HomeTask04Java.jar']>
timeout_s = 12

    def _wait_for_register(process: Popen, timeout_s: float) -> None:
        deadline = time.monotonic() + timeout_s
        url = f"{_LOCAL_SERVER_URL}/register"
        while time.monotonic() < deadline:
            if process.poll() is not None:
>               raise RuntimeError(f"Java server exited with status {process.returncode}")
E               RuntimeError: Java server exited with status 1

tests/ru/hse/client/TestServerClientSystem.py:22: RuntimeError
---------------------------- Captured stderr setup -----------------------------
The operation couldn’t be completed. Unable to locate a Java Runtime.
Please visit http://www.java.com for information on installing Java.

______ ERROR at setup of TestServerClientSystem.test_client_login_success ______

self = <TestServerClientSystem.TestServerClientSystem object at 0x1092070e0>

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
>               _wait_for_register(process, timeout_s=12)

tests/ru/hse/client/TestServerClientSystem.py:77: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

process = <Popen: returncode: 1 args: ['/usr/bin/java', '-jar', 'HomeTask04Java.jar']>
timeout_s = 12

    def _wait_for_register(process: Popen, timeout_s: float) -> None:
        deadline = time.monotonic() + timeout_s
        url = f"{_LOCAL_SERVER_URL}/register"
        while time.monotonic() < deadline:
            if process.poll() is not None:
>               raise RuntimeError(f"Java server exited with status {process.returncode}")
E               RuntimeError: Java server exited with status 1

tests/ru/hse/client/TestServerClientSystem.py:22: RuntimeError
=========================== short test summary info ============================
ERROR tests/ru/hse/client/TestServerClientSystem.py::TestServerClientSystem::test_client_register_success
ERROR tests/ru/hse/client/TestServerClientSystem.py::TestServerClientSystem::test_client_login_success
69 passed, 2 errors in 0.41s
````
