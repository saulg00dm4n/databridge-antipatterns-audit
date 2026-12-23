from dataclasses import dataclass, field


@dataclass(frozen=True)
class ImportResult:
    status: str
    imported: int
    errors: tuple = field(default_factory=tuple)
    conflicts: tuple = field(default_factory=tuple)


class ImportService:
    def __init__(self, decoder, store):
        self.decoder = decoder
        self.store = store

    def load(self, source, lines):
        count = 0
        errors = []
        conflicts = []

        for line_no, line in enumerate(lines, start=1):
            reading = self.decoder.decode(source, line)
            if reading is None:
                errors.append((line_no, line, "invalid_row"))
                continue

            outcome = self.store.save(reading)
            if outcome == "SAVED":
                count += 1
            elif outcome == "CONFLICT":
                conflicts.append((line_no, reading.external_id, reading.value))

        if errors or conflicts:
            status = "FAILED" if count == 0 else "PARTIAL"
            return ImportResult(status, count, tuple(errors), tuple(conflicts))
        return ImportResult("SUCCESS", count)