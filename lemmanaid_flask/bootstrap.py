from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from flask import Flask

from lemmanaid_flask.services.isabelle_service import IsabelleService
from lemmanaid_flask.services.jobs_service import JobsService
from lemmanaid_flask.services.model_service import ModelService
from lemmanaid_flask.services.roughspec_service import RoughSpecService
from lemmanaid_flask.services.warmup_manager import WarmupManager


@dataclass(frozen=True)
class ServiceRegistry:
    isabelle_service: IsabelleService
    jobs_service: JobsService
    roughspec_service: RoughSpecService
    model_service: ModelService
    pure_neural_model_service: ModelService
    warmup_manager: WarmupManager


def _resolve_roughspec_import_path(project_root: Path, roughspec_import: str) -> str:
    roughspec_path = Path(roughspec_import)
    if roughspec_path.is_absolute():
        return str(roughspec_path)
    return str((project_root.parent / roughspec_import).resolve())


def build_services(app: Flask, project_root: Path) -> ServiceRegistry:
    isabelle_service = IsabelleService(
        connector_name=app.config["ISABELLE_CONNECTOR_NAME"],
        working_directory=app.config["ISABELLE_WORKING_DIRECTORY"],
    )
    jobs_service = JobsService(
        isabelle_service=isabelle_service,
        max_workers=app.config["SYMBOL_JOB_WORKERS"],
    )

    roughspec_service = RoughSpecService(
        isabelle_service=isabelle_service,
        roughspec_import_path=_resolve_roughspec_import_path(
            project_root, app.config["ROUGHSPEC_IMPORT_PATH"]
        ),
        timeout_seconds=app.config["ROUGHSPEC_TIMEOUT_SECONDS"],
        max_candidates=app.config["ROUGHSPEC_MAX_CANDIDATES"],
    )

    model_kwargs = {
        "base_model_name": app.config["FINETUNED_BASE_MODEL_NAME"],
        "device_map": app.config["LLM_DEVICE_MAP"],
        "trust_remote_code": app.config["LLM_TRUST_REMOTE_CODE"],
        "max_seq_length": app.config["LLM_MAX_SEQ_LENGTH"],
        "input_truncation_buffer": app.config["LLM_INPUT_TRUNCATION_BUFFER"],
        "max_new_tokens": app.config["LLM_MAX_NEW_TOKENS"],
    }
    model_service = ModelService(
        model_name=app.config["FINETUNED_MODEL_NAME"],
        **model_kwargs,
    )
    pure_neural_model_service = ModelService(
        model_name=app.config["PURE_NEURAL_MODEL_NAME"],
        **model_kwargs,
    )

    warmup_manager = WarmupManager(
        isabelle_service=isabelle_service,
        model_services={
            "neuro_symbolic": model_service,
            "pure_neural": pure_neural_model_service,
        },
    )

    return ServiceRegistry(
        isabelle_service=isabelle_service,
        jobs_service=jobs_service,
        roughspec_service=roughspec_service,
        model_service=model_service,
        pure_neural_model_service=pure_neural_model_service,
        warmup_manager=warmup_manager,
    )
