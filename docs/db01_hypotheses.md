# Гипотезы по обращению DB-01

1. Потеря/маскировка некорректных строк: `CsvDecoder.decode` (`databridge/parser.py`) возвращает `None`, а `ImportService.load` (`databridge/importer.py`) возвращает `SUCCESS` без отчёта об ошибках.
2. Нет контроля ключа `(source, external_id)`: `ReadingStore.save` (`databridge/records.py`) делает `append`, из-за чего повтор или конфликт значения меняет сводку.
3. Блокировка ретрая: `JobRegistry.register` (`databridge/jobs.py`) фиксирует `job_id` до завершения загрузки.