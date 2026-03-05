from threading import Lock
from typing import Any

from isabelle_connector.isabelle_connector import IsabelleConnector
from isabelle_connector.isabelle_types import Theory

from lemmanaid_flask.domain.theory_parser import consts_of_theory, pretty_type, thy_from_text


class IsabelleService:
    def __init__(self, *, connector_name: str, working_directory: str):
        self._connector_name = connector_name
        self._working_directory = working_directory
        self._connector: IsabelleConnector | None = None
        self._connector_lock = Lock()

    def _get_connector(self) -> IsabelleConnector:
        if self._connector is None:
            with self._connector_lock:
                if self._connector is None:
                    self._connector = IsabelleConnector(
                        name=self._connector_name,
                        working_directory=self._working_directory,
                    )
                    self._ensure_hol_session(self._connector)
        return self._connector

    @staticmethod
    def _ensure_hol_session(connector: IsabelleConnector) -> None:
        # Pre-create and retain a HOL session so first theory use avoids session startup latency.
        if "HOL" in connector.session_dict and connector.session_dict["HOL"]:
            return

        hol_session_id = connector._client.session_start("HOL", dirs=connector.session_dirs)
        connector.session_dict["HOL"] = [hol_session_id]
        connector.session_counter["HOL"] = 0

    @property
    def working_directory(self) -> str:
        return self._working_directory

    def warmup(self) -> None:
        self._get_connector()

    @staticmethod
    def _has_isabelle_errors(errs: Any) -> bool:
        if not errs:
            return False
        if isinstance(errs, dict):
            return any(bool(messages) for messages in errs.values())
        if isinstance(errs, (list, tuple, set)):
            return any(bool(item) for item in errs)
        return True

    def has_errors(self, errs: Any) -> bool:
        return self._has_isabelle_errors(errs)

    @staticmethod
    def _has_isabelle_data(data: Any) -> bool:
        if not data:
            return False
        if isinstance(data, dict):
            return any(bool(values) for values in data.values())
        if isinstance(data, (list, tuple, set)):
            return any(bool(item) for item in data)
        return True

    def has_data(self, data: Any) -> bool:
        return self._has_isabelle_data(data)

    def run_theories(
        self,
        theories: list[Theory],
        *,
        rm_if_temp: bool = False,
        use_cache: bool = True,
    ) -> tuple[dict[Any, list[Any]], dict[Any, list[Any]]]:
        connector = self._get_connector()
        with self._connector_lock:
            return connector.use_theories(
                theories,
                rm_if_temp=rm_if_temp,
                use_cache=use_cache,
            )

    def extract_symbols(self, theory_src: str) -> list[dict[str, Any]]:
        theory = thy_from_text(theory_src, working_directory=self._working_directory)
        theory.write_to_file()
        const_theory = consts_of_theory(theory)

        _, errs = self.run_theories([theory])
        if self.has_errors(errs):
            raise RuntimeError(f"Failed to process source theory: {errs}")

        data, errs = self.run_theories([const_theory])
        if self.has_errors(errs):
            raise RuntimeError(f"Failed to extract constants theory: {errs}")
        if not self.has_data(data):
            raise RuntimeError("Failed to extract constants theory: no data returned")

        consts = list(data.values())[0][0]
        consts = sorted(consts, key=lambda item: (len(item[0]), item[0]))
        return [
            {"id": i + 1, "symbol": name, "type": pretty_type(typ)}
            for i, (name, typ) in enumerate(consts)
        ]
