from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from threading import Lock
from typing import Any
from uuid import uuid4

from lemmanaid_flask.services.isabelle_service import IsabelleService


class JobsService:
    def __init__(self, *, isabelle_service: IsabelleService, max_workers: int = 1):
        self._isabelle_service = isabelle_service
        self._executor = ThreadPoolExecutor(max_workers=max_workers)
        self._jobs: dict[str, dict[str, Any]] = {}
        self._jobs_lock = Lock()

    @staticmethod
    def _utc_now_iso() -> str:
        return datetime.now(timezone.utc).isoformat()

    def create_symbol_job(self, theory_src: str) -> str:
        job_id = uuid4().hex
        with self._jobs_lock:
            self._jobs[job_id] = {
                "id": job_id,
                "status": "queued",
                "created_at": self._utc_now_iso(),
                "data": [],
                "error": None,
            }

        self._executor.submit(self._run_symbol_job, job_id, theory_src)
        return job_id

    def _run_symbol_job(self, job_id: str, theory_src: str) -> None:
        with self._jobs_lock:
            job = self._jobs.get(job_id)
            if job is None:
                return
            job["status"] = "running"
            job["started_at"] = self._utc_now_iso()

        try:
            symbols = self._isabelle_service.extract_symbols(theory_src)
            with self._jobs_lock:
                job = self._jobs.get(job_id)
                if job is None:
                    return
                job["status"] = "completed"
                job["data"] = symbols
                job["completed_at"] = self._utc_now_iso()
        except Exception as exc:
            with self._jobs_lock:
                job = self._jobs.get(job_id)
                if job is None:
                    return
                job["status"] = "failed"
                job["error"] = str(exc)
                job["completed_at"] = self._utc_now_iso()

    def get_job_payload(self, job_id: str) -> dict[str, Any] | None:
        with self._jobs_lock:
            job = self._jobs.get(job_id)
            if job is None:
                return None

            return {
                "id": job["id"],
                "status": job["status"],
                "error": job["error"],
                "data": job["data"] if job["status"] == "completed" else [],
            }
