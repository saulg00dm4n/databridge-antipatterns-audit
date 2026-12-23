from .importer import ImportResult


class JobRegistry:
    def __init__(self):
        self._jobs = set()

    def is_completed(self, job_id):
        return job_id in self._jobs

    def mark_completed(self, job_id):
        self._jobs.add(job_id)

    def register(self, job_id):
        if job_id in self._jobs:
            return False
        self._jobs.add(job_id)
        return True


class JobRunner:
    def __init__(self, registry, importer):
        self.registry = registry
        self.importer = importer

    def run(self, job_id, source, lines):
        if hasattr(self.registry, "is_completed") and self.registry.is_completed(job_id):
            return ImportResult("SKIPPED", 0)

        result = self.importer.load(source, lines)
        if result.status == "SUCCESS" and hasattr(self.registry, "mark_completed"):
            self.registry.mark_completed(job_id)
        return result