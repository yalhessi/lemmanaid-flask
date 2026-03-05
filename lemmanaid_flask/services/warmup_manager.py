from datetime import datetime, timezone
from threading import Lock, Thread
from typing import Any

from lemmanaid_flask.services.isabelle_service import IsabelleService
from lemmanaid_flask.services.model_service import ModelService


class WarmupManager:
    def __init__(
        self,
        *,
        isabelle_service: IsabelleService,
        model_services: dict[str, ModelService],
    ):
        self._isabelle_service = isabelle_service
        self._model_services = model_services
        self._lock = Lock()
        self._thread: Thread | None = None
        self._status: dict[str, Any] = {
            "state": "idle",
            "started_at": None,
            "ended_at": None,
            "tasks": {
                "isabelle": {"state": "pending", "error": None},
                **{
                    f"model:{name}": {"state": "pending", "error": None}
                    for name in model_services
                },
            },
        }

    @staticmethod
    def _utc_now_iso() -> str:
        return datetime.now(timezone.utc).isoformat()

    def start(self) -> None:
        with self._lock:
            if self._thread is not None and self._thread.is_alive():
                return
            if self._status["state"] == "completed":
                return

            self._status["state"] = "running"
            self._status["started_at"] = self._utc_now_iso()
            self._status["ended_at"] = None
            for task in self._status["tasks"].values():
                task["state"] = "pending"
                task["error"] = None

            self._thread = Thread(target=self._run, name="warmup-manager", daemon=True)
            self._thread.start()

    def _run_task(self, task_name: str, fn) -> None:
        with self._lock:
            self._status["tasks"][task_name]["state"] = "running"

        try:
            fn()
            with self._lock:
                self._status["tasks"][task_name]["state"] = "completed"
        except Exception as exc:  # noqa: BLE001
            with self._lock:
                self._status["tasks"][task_name]["state"] = "failed"
                self._status["tasks"][task_name]["error"] = str(exc)

    def _run(self) -> None:
        self._run_task("isabelle", self._isabelle_service.warmup)
        for name, service in self._model_services.items():
            self._run_task(f"model:{name}", service.warmup)

        with self._lock:
            has_failures = any(task["state"] == "failed" for task in self._status["tasks"].values())
            self._status["state"] = "failed" if has_failures else "completed"
            self._status["ended_at"] = self._utc_now_iso()

    def get_status(self) -> dict[str, Any]:
        with self._lock:
            return {
                "state": self._status["state"],
                "started_at": self._status["started_at"],
                "ended_at": self._status["ended_at"],
                "tasks": {k: dict(v) for k, v in self._status["tasks"].items()},
            }
