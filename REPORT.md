# Техническое заключение
Торяник Максим Александрович / 2023-ФГиИБ-ИСиТ-2б / 02_databridge_python / локальный репозиторий (тег `final`), удалённый репозиторий: https://github.com/saulg00dm4n/databridge-antipatterns-audit (тег `final`) / Python 3.10.4

## 1. Исходное состояние
- Запуск: `python -m databridge.app` и `python -m unittest discover -s tests -v`.
- Исходные тесты (`tests/test_smoke.py`): 3 теста (`test_import`, `test_repeat`, `test_separate_sources`) — зелёные (`artifacts/smoke_baseline.txt`, `artifacts/app_baseline.txt`).
- Поток данных: `JobRunner.run` -> `JobRegistry` -> `ImportService.load` -> `CsvDecoder.decode` -> `ReadingStore.save` -> `Analytics.summary` (память процесса, без БД и сети).

## 2. Журнал расследования
| ID инцидента | Ожидаемое | Фактическое | Гипотеза | Эксперимент/тест | Результат | Коммит |
|---|---|---|---|---|---|---|
| 01 | Конфликт при смене значения по `(source, external_id)`, отчёт об ошибках строк, ретрай после сбоя | Молчаливый `append`, `SUCCESS` на битых строках, ранняя регистрация `job_id` | Нет ключа уникальности, ошибки глотаются, `job_id` фиксируется до успеха | `test_investigation.py` (`db01_fail.txt` -> `db01_after_fix.txt`) | Упал до фикса, прошёл после | `test(db-01)` / `fix(databridge)` |
| 02 | Не выдано | — | — | — | Карточка №2 отсутствует | — |
| 03 | Не выдано | — | — | — | Карточка №3 отсутствует | — |

## 3. Карточка дефекта
- Файлы/методы: `databridge/records.py` (`ReadingStore.save`), `databridge/importer.py` (`ImportService.load`), `databridge/jobs.py` (`JobRunner.run`).
- Нарушено: уникальность ключа `(source, external_id)`, возврат `PARTIAL`/`FAILED` с номером строки, повтор `job_id` после ошибки.
- Почему smoke были зелёными: не проверяли конфликты значений, битые строки и ретрай после `FAILED`.
- Антипаттерны: silent error swallowing, отсутствие контроля инварианта хранилища, преждевременная фиксация состояния задания.
- Исправление: проверка ключа/конфликта в `ReadingStore`, поля `errors`/`conflicts` в `ImportResult`, отложенная фиксация завершённого `job_id`.
- Альтернативы: строгая транзакционность с откатом всей пачки (не подходит под частичный импорт из `README`).

## 4. Граф причин
- Подтверждено: `CsvDecoder` -> `None` / `ReadingStore.append` -> занижение или искажение сводки -> `SUCCESS` скрывает потерю данных.
- Риски (без карточек №2–№4): `data/shift.csv` в архиве пуст; нет персистентности и защиты от конкурентного доступа.

## 5. Изменение требований
- Карточка №4 не выдавалась. Добавлено 6 новых проверок в `tests/test_investigation.py`; контракты `test_smoke.py` сохранены.

## 6. Итог
- Регрессия: 9 тестов (`OK`), лог в `artifacts/regression_final.txt`.
- История Git: `baseline` -> `test(db-01)` -> `fix(databridge)` -> тег `final`.
- Подходы к главному дефекту: (1) точечный контроль ключа + `PARTIAL`/`FAILED` (выбран — минимальный риск), (2) полный откат батча при любой ошибке.
- Рекомендации: запросить карточки №2–№4, добавить валидацию `data/shift.csv`, вынести хранение в БД при переходе в прод.