from pathlib import Path

from flask import Flask

from lemmanaid_flask.bootstrap import ServiceRegistry, build_services
from lemmanaid_flask.config import Config
from lemmanaid_flask.extensions import SERVICES_EXTENSION_KEY
from lemmanaid_flask.routes import generation_bp, main_bp, roughspec_bp, symbol_jobs_bp


def _register_extensions(app: Flask, services: ServiceRegistry) -> None:
    app.extensions[SERVICES_EXTENSION_KEY] = services

    # Backward compatibility for code still using direct extension keys.
    app.extensions["isabelle_service"] = services.isabelle_service
    app.extensions["jobs_service"] = services.jobs_service
    app.extensions["roughspec_service"] = services.roughspec_service
    app.extensions["model_service"] = services.model_service
    app.extensions["pure_neural_model_service"] = services.pure_neural_model_service
    app.extensions["warmup_manager"] = services.warmup_manager


def create_app(config_object: type[Config] = Config) -> Flask:
    package_dir = Path(__file__).resolve().parent
    project_root = package_dir.parent

    app = Flask(
        __name__,
        template_folder=str(project_root / "templates"),
        static_folder=str(project_root / "static"),
    )
    app.config.from_object(config_object)

    services = build_services(app, project_root)
    _register_extensions(app, services)

    app.register_blueprint(main_bp)
    app.register_blueprint(symbol_jobs_bp)
    app.register_blueprint(generation_bp)
    app.register_blueprint(roughspec_bp)
    if app.config["WARMUP_ON_START"]:
        services.warmup_manager.start()
    return app
