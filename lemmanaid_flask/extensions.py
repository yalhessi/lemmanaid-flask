from __future__ import annotations

from flask import current_app

from lemmanaid_flask.bootstrap import ServiceRegistry

SERVICES_EXTENSION_KEY = "services"


def get_services() -> ServiceRegistry:
    services = current_app.extensions.get(SERVICES_EXTENSION_KEY)
    if services is None:
        raise RuntimeError("Service registry is not initialized.")
    return services
