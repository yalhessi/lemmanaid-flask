from uuid import uuid4

from isabelle_connector.isabelle_types import Theory

from lemmanaid_flask.services.isabelle_service import IsabelleService


class RoughSpecService:
    _ERR_PREFIX = "__ROUGHSPEC_ERROR__:"

    def __init__(
        self,
        *,
        isabelle_service: IsabelleService,
        roughspec_import_path: str,
        timeout_seconds: int = 60,
        max_candidates: int = 10,
    ):
        self._isabelle_service = isabelle_service
        self._roughspec_import_path = roughspec_import_path
        self._timeout_seconds = timeout_seconds
        self._max_candidates = max_candidates

    @staticmethod
    def _normalize_template_symbols(text: str) -> str:
        # Isabelle ASCII symbol escapes can trip ML string lexing in generated code.
        replacements = {
            "\\<Longrightarrow>": "⟹",
            "\\<Rightarrow>": "⇒",
            "\\<forall>": "∀",
            "\\<exists>": "∃",
            "\\<and>": "∧",
            "\\<or>": "∨",
            "\\<not>": "¬",
        }
        normalized = text
        for src, dst in replacements.items():
            normalized = normalized.replace(src, dst)
        return normalized

    @staticmethod
    def _escape_ml_string(text: str) -> str:
        escaped = text.replace("\\", "\\\\")
        escaped = escaped.replace('"', '\\"')
        escaped = escaped.replace("\n", "\\n")
        escaped = escaped.replace("\r", "")
        return escaped

    def _build_query(self, template: str, symbols: list[str]) -> str:
        normalized_template = self._normalize_template_symbols(template)
        escaped_template = self._escape_ml_string(normalized_template)
        escaped_symbols = [f'"{self._escape_ml_string(symbol)}"' for symbol in symbols]
        symbols_ml = "[" + ", ".join(escaped_symbols) + "]"
        max_candidates = max(0, self._max_candidates)
        timeout_seconds = max(1, self._timeout_seconds)

        return f"""
            let
                val template_str = \"{escaped_template}\";
                val funs = {symbols_ml};
                val cands = Timeout.apply_physical
                    (Time.fromSeconds {timeout_seconds})
                    (fn () => RoughSpec.templateCandidatesPoly @{{context}} template_str funs)
                    ();
                val pretty = map (Print_Mode.setmp [] (Syntax.string_of_term @{{context}})) cands;
                val limited =
                    if {max_candidates} > 0 andalso length pretty > {max_candidates}
                    then List.take (pretty, {max_candidates})
                    else pretty;
                val res = limited
            in
                res
            end
            handle
                Timeout.TIMEOUT _ => [\"{self._ERR_PREFIX}timeout\"]
              | ERROR msg => [\"{self._ERR_PREFIX}error:\" ^ msg]
              | exn => [\"{self._ERR_PREFIX}exception:\" ^ Runtime.exn_message exn]
        """

    def get_template_candidates_poly(self, template: str, symbols: list[str]) -> list[str]:
        query = self._build_query(template, symbols)
        theory = Theory(
            name=f"RoughSpec_Cands_{uuid4().hex[:12]}",
            working_directory=self._isabelle_service.working_directory,
            imports=[self._roughspec_import_path],
            queries=[f"ML\\<open>\n{query}\n\\<close>\n"],
            is_temp=True,
        )

        data, errs = self._isabelle_service.run_theories([theory])
        if self._isabelle_service.has_errors(errs) and not self._isabelle_service.has_data(data):
            raise RuntimeError(f"RoughSpec Isabelle error: {errs}")
        if not self._isabelle_service.has_data(data):
            return []

        result_values = list(data.values())
        if not result_values or not result_values[0]:
            return []

        candidates = result_values[0][0]
        if not isinstance(candidates, list):
            raise RuntimeError("Unexpected RoughSpec output format")

        if candidates and isinstance(candidates[0], str) and candidates[0].startswith(self._ERR_PREFIX):
            marker = candidates[0][len(self._ERR_PREFIX) :]
            if marker == "timeout":
                raise RuntimeError("RoughSpec timed out")
            raise RuntimeError(f"RoughSpec failed: {marker}")

        return [str(candidate) for candidate in candidates]
