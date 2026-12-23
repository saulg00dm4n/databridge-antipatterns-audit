from dataclasses import dataclass


@dataclass(frozen=True)
class Reading:
    source: str
    external_id: str
    value: int


class ReadingStore:
    def __init__(self):
        self._by_key = {}
        self._rows = []

    def save(self, reading):
        key = (reading.source, reading.external_id)
        existing = self._by_key.get(key)
        if existing is not None:
            if existing.value == reading.value:
                return "DUPLICATE"
            return "CONFLICT"
        self._by_key[key] = reading
        self._rows.append(reading)
        return "SAVED"

    def all(self):
        return list(self._rows)