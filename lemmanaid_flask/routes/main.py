from flask import Blueprint, jsonify, render_template, request

from lemmanaid_flask.extensions import get_services

main_bp = Blueprint("main", __name__)
DEFAULT_SCRATCH_THEORY = """theory Scratch
imports Main
begin

end
"""


@main_bp.route("/")
def index():
    return render_template(
        "index.html",
        src_thy=DEFAULT_SCRATCH_THEORY,
        data=[],
        job_id=None,
        job_status=None,
        job_error=None,
    )


# Dummy function for generating templates
def generate_templates(function_names: list[str]) -> list[str]:
    return [f"Template for {name}" for name in function_names]


@main_bp.route("/generate_templates", methods=["POST"])
def handle_generate_templates():
    data = request.json

    function_names = data.get("function_names", []) if data else []
    if not isinstance(function_names, list):
        return jsonify({"error": "function_names must be a list"}), 400

    templates = generate_templates(function_names)
    return jsonify({"templates": templates})


@main_bp.route("/warmup_status", methods=["GET"])
def warmup_status():
    return jsonify(get_services().warmup_manager.get_status()), 200
