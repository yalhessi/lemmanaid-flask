# LemmaNAID Flask Server
Flask server for symbol extraction and candidate generation workflows used by LemmaNAID.

## What this service does
- Serves the web UI (`/`).
- Extracts symbols from Isabelle theories asynchronously.
- Generates neuro-symbolic and pure-neural template candidates from selected symbols.
- Queries RoughSpec candidate generation in Isabelle/ML.

## Prerequisites
- Python 3.12+.
- Isabelle runtime available through the Python `isabelle_connector` package.
- Access to the model/data code used by `lemma_exploration.dataset`.

This repository is designed to run either:
- Standalone, if all Python dependencies are installed and importable.
- As a submodule inside the original monorepo, where sibling packages are available.

## Setup
```bash
conda create --name lemmanaid python=3.12
conda activate lemmanaid
pip install -r requirements.txt
```

If `isabelle_connector` and/or `lemma_exploration` are not available from your environment, app startup or model routes will fail.

## Run locally
```bash
flask run
```

Server defaults to Flask's local development server on `http://127.0.0.1:5000`.

## Key routes
- `GET /` - Web UI.
- `POST /get_symbols` - Queue symbol extraction job (`theory_src` form field).
- `GET /jobs/<job_id>` - Poll symbol extraction job.
- `POST /generate_templates_from_symbols` - Neuro-symbolic generation.
- `POST /generate_pure_neural_candidate` - Pure-neural generation.
- `POST /roughspec_candidates` - RoughSpec candidate generation.
- `GET /warmup_status` - Warmup state for backend services.

## Notes for submodule integration
- Relative RoughSpec import path is resolved from the parent of this repository (`template-eval/RoughSpec` by default).
- If parent-repo layout differs, update `ROUGHSPEC_IMPORT_PATH` in `lemmanaid/config.py`.

