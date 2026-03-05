from flask import Blueprint, jsonify, request

from lemmanaid_flask.extensions import get_services
from lemmanaid_flask.routes.payloads import extract_symbol_names

roughspec_bp = Blueprint("roughspec", __name__)


@roughspec_bp.route("/roughspec_candidates", methods=["POST"])
def roughspec_candidates():
    payload = request.get_json(silent=True) or {}
    template = str(payload.get("template", "")).strip()
    selected_symbols = payload.get("selected_symbols", [])

    if not template:
        return jsonify({"error": "Template is required."}), 400

    if not isinstance(selected_symbols, list) or len(selected_symbols) == 0:
        return jsonify({"error": "At least one selected symbol is required."}), 400

    used_symbols = extract_symbol_names(selected_symbols)
    if not used_symbols:
        return jsonify({"error": "No valid symbols were provided."}), 400

    roughspec_service = get_services().roughspec_service
    try:
        candidates = roughspec_service.get_template_candidates_poly(
            template=template,
            symbols=used_symbols,
        )
    except Exception as exc:
        message = str(exc)
        error_payload = {"error": message}
        if "timed out" in message.lower():
            error_payload["error_code"] = "timeout"
        return jsonify(error_payload), 500

    return (
        jsonify(
            {
                "template": template,
                "used_symbols": used_symbols,
                "candidates": candidates,
                "count": len(candidates),
            }
        ),
        200,
    )
