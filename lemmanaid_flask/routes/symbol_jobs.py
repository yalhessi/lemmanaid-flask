from flask import Blueprint, jsonify, request

from lemmanaid_flask.extensions import get_services

symbol_jobs_bp = Blueprint("symbol_jobs", __name__)


@symbol_jobs_bp.route("/get_symbols", methods=["POST"])
def get_symbols():
    theory_src = request.form.get("theory_src", "")
    if not theory_src.strip():
        return jsonify({"error": "Theory source is required."}), 400

    job_id = get_services().jobs_service.create_symbol_job(theory_src)
    return jsonify({"job_id": job_id, "status": "queued"}), 202


@symbol_jobs_bp.route("/jobs/<job_id>", methods=["GET"])
def get_job(job_id: str):
    payload = get_services().jobs_service.get_job_payload(job_id)

    if payload is None:
        return jsonify({"error": "job not found"}), 404

    status_code = 200 if payload["status"] in {"completed", "failed"} else 202
    return jsonify(payload), status_code
