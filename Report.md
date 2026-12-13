# ДЗ 6. Статический анализ и CI

[Запуск GitHub Actions](https://github.com/n1ghtmatr3v/TESTS_HW6/actions/runs/49140072257) на коммите `f53a6c9` завершился успешно. Все шесть проверок вернули код 0, и прошёл 71 тест, включая два системных с Java-сервером. Консольный вывод опубликован в артефакте `static-analysis-report`.

## Результаты до и после

| Проверка | Исходный проект | После исправлений |
| --- | --- | --- |
| Black | 12 файлов требовали форматирования, `AccountManager.py` не разбирался. [Лог](https://github.com/n1ghtmatr3v/TESTS_HW6/blob/f53a6c95d43aeca42aac2b7c70a4f5ed27ef9b1e/reports/before/01-black.txt) | Код 0 |
| Flake8 | 56 замечаний в исходнике, включая `E999`. После правки отступа — 84 замечания. [Лог](https://github.com/n1ghtmatr3v/TESTS_HW6/blob/f53a6c95d43aeca42aac2b7c70a4f5ed27ef9b1e/reports/before/02-flake8.txt) | Код 0 |
| Когнитивная сложность | 4 функции выше порога 7, значения 11, 8, 9 и 8. [Лог](https://github.com/n1ghtmatr3v/TESTS_HW6/blob/f53a6c95d43aeca42aac2b7c70a4f5ed27ef9b1e/reports/before/03-complexity.txt) | Код 0, максимум 5 локально |
| Pyrefly | 39 ошибок в исходном запуске. После правки отступа осталось 18. [Лог](https://github.com/n1ghtmatr3v/TESTS_HW6/blob/f53a6c95d43aeca42aac2b7c70a4f5ed27ef9b1e/reports/before/04-pyrefly.txt) | Код 0, ошибок нет |
| Vulture | Ошибка разбора. После правки отступа — 34 замечания. [Лог](https://github.com/n1ghtmatr3v/TESTS_HW6/blob/f53a6c95d43aeca42aac2b7c70a4f5ed27ef9b1e/reports/before/05-vulture.txt) | Код 0 с точечным белым списком |
| Bandit | 12 замечаний. После восстановления разбора всех файлов — 16. [Лог](https://github.com/n1ghtmatr3v/TESTS_HW6/blob/f53a6c95d43aeca42aac2b7c70a4f5ed27ef9b1e/reports/before/06-bandit.txt) | Код 0 с двумя точечными исключениями |
| pytest | 4 ошибки сбора из-за отступа. [Лог](https://github.com/n1ghtmatr3v/TESTS_HW6/blob/f53a6c95d43aeca42aac2b7c70a4f5ed27ef9b1e/reports/before/07-pytest.txt) | Код 0 в CI, прошёл 71 тест |

[Промежуточные логи после исправления отступа](https://github.com/n1ghtmatr3v/TESTS_HW6/tree/f53a6c95d43aeca42aac2b7c70a4f5ed27ef9b1e/reports/indentation-only) · [Локальный прогон после правок](https://github.com/n1ghtmatr3v/TESTS_HW6/blob/f53a6c95d43aeca42aac2b7c70a4f5ed27ef9b1e/reports/after/01-07-local.md).

## Исправления

**Форматирование и сложность.** Вернул `call_register` внутрь `AccountManager`, чтобы файл разбирался и тесты собирались. Black поправил переносы, пробелы, пустые строки и окончания файлов. Удалил лишние импорты, повторный импорт `Lock`, генерацию ключа с неизвестным `random` и отладочную задержку с неизвестным `timeout`. В `.flake8` выставил 88 символов, как у Black. `CCR001` проверяется отдельным шагом с порогом 7. Общий разбор ответов вынесен из методов `withdraw`, `deposit` и `get_balance`. Их оценки снизились с 11, 8 и 9 до 3, 2 и 3. После разделения разбора заголовка и тела сложность `OperationResponse.from_string` снизилась с 8 до 4.

**Типы и мёртвый код.** Использовал исходный `pyrefly.toml`, добавил `types-requests` для HTTP-клиента. Проверяю наличие источника, пароля и сессии перед вызовом. Для `deposit` имя аргумента приведено к интерфейсу, в JSON сохранено поле `amount`. `get_exceptions` типизирован как список для срезов. `OperationException` принимает один объект ответа, а `__str__` возвращает строку. Рабочие константы ответов получили `ClassVar`. Удалены недостижимый код после `return` и в `elif False`, демонстрационный `helper_function`, дубликат `ping_server` и восемь неиспользуемых экземпляров ответов. В белом списке Vulture сохранены публичные методы `ping` и `get_account_manager`, а также поля сериализации, которые читает `javaobj`.

**Замечания Bandit.**

- `B101`, `B107`. Рабочие `assert` заменил явными проверками. Значение пароля по умолчанию изменил на `None`.
- `B113`, `B501`. Общий HTTP-метод задаёт 3,05 секунды на подключение и 10 секунд на чтение. Восстановил проверку сертификатов HTTPS. Таймаут возвращается как ошибка соединения.
- `B311`, `B403`. Удалил генерацию неиспользуемого ключа и `pickle`. Для чисел и логических значений режим 2 использует Java-совместимый формат через `javaobj`.
- `B602`, `B404`, `B603`. `ping` получает проверенный адрес отдельным аргументом, использует абсолютный путь к программе и ограничивает время каждой попытки. Для импорта `subprocess` и вызова `ping` оставлены два локальных `nosec`. Проверка охватывает все уровни тяжести.

**Системные тесты.** ID сессии `0` обрабатывается при регистрации и выходе. Перед стартом сценариев фикстура ждёт HTTP 200 от `POST /register` с пустыми полями. Так тесты проверяют готовность маршрута после открытия порта. При завершении или ошибке запуска процесс Java закрывается.

## Отдельная проверка tests

- **Vulture.** Удалил неиспользуемые локальные переменные и исправил опечатку `activeSession`. После чистки осталось 84 ложных срабатывания с низкой уверенностью. Pytest вызывает `server_for_tests` через `autouse`, а моки используют `return_value` и `side_effect` при вызове. [До](https://github.com/n1ghtmatr3v/TESTS_HW6/blob/f53a6c95d43aeca42aac2b7c70a4f5ed27ef9b1e/reports/before/08-vulture-tests.txt) · [После](https://github.com/n1ghtmatr3v/TESTS_HW6/blob/f53a6c95d43aeca42aac2b7c70a4f5ed27ef9b1e/reports/after/08-vulture-tests.txt).
- **Bandit.** Остались 142 срабатывания `B101` на утверждения pytest и 32 срабатывания `B105` на фиктивные пароли. `B404` и `B603` относятся к запуску приложенного JAR без оболочки. Для Java используется абсолютный путь, что устранило `B607`. Случайные суффиксы заменены UUID для уникальности логинов (`B311`), а широкие обработчики исключений при остановке сервера — обработкой конкретных ситуаций (`B110`). [До](https://github.com/n1ghtmatr3v/TESTS_HW6/blob/f53a6c95d43aeca42aac2b7c70a4f5ed27ef9b1e/reports/before/09-bandit-tests.txt) · [После](https://github.com/n1ghtmatr3v/TESTS_HW6/blob/f53a6c95d43aeca42aac2b7c70a4f5ed27ef9b1e/reports/after/09-bandit-tests.txt).

Workflow запускается на `push` и `pull_request`. Версии инструментов закреплены в `requirements-ci.txt`, Java 17 нужна системным тестам. Скрипт выполняет проверки по порядку, сохраняет вывод и коды возврата и возвращает ошибку при сбое любой команды. `.gitignore` исключает кэши и сгенерированный отчёт из коммитов.
