from flask import Blueprint, jsonify, request

from lemmanaid_flask.extensions import get_services
from lemmanaid_flask.routes.payloads import clean_selected_symbols

generation_bp = Blueprint("generation", __name__)


@generation_bp.route("/generate_templates_from_symbols", methods=["POST"])
def generate_templates_from_symbols():
    payload = request.get_json(silent=True) or {}
    cleaned_symbols = clean_selected_symbols(payload.get("selected_symbols", []))
    if len(cleaned_symbols) == 0:
        return jsonify({"error": "At least one selected symbol is required."}), 400

    model_service = get_services().model_service
    try:
        result = model_service.generate_from_symbols(cleaned_symbols)
    except Exception as exc:
        return jsonify({"error": str(exc)}), 500

    return jsonify({"result": result, "used_symbols": cleaned_symbols}), 200


@generation_bp.route("/generate_pure_neural_candidate", methods=["POST"])
def generate_pure_neural_candidate():
    payload = request.get_json(silent=True) or {}
    cleaned_symbols = clean_selected_symbols(payload.get("selected_symbols", []))
    if len(cleaned_symbols) == 0:
        return jsonify({"error": "At least one selected symbol is required."}), 400

    model_service = get_services().pure_neural_model_service
    try:
        result = model_service.generate_from_symbols(cleaned_symbols)
    except Exception as exc:
        return jsonify({"error": str(exc)}), 500

    return jsonify({"result": result, "used_symbols": cleaned_symbols}), 200
