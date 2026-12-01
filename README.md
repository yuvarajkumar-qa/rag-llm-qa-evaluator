# RAG & LLM Quality Assertion Suite (`rag-llm-qa-evaluator`)

A Python + PyTest quality evaluation and regression-gating suite for a Retrieval-Augmented Generation (RAG) policy assistant.

## What This Suite Tests
- **Response Contract & Latency SLA:** Validates Pydantic output structure, non-empty responses, and sub-500ms execution time.
- **Retrieval Precision & Refusal Accuracy:** Verifies expected policy sections are retrieved and unanswerable/out-of-scope questions are safely refused without hallucination.
- **Groundedness & Guardrails:** Checks required policy facts, blocks forbidden/hallucinated claims, and tests prompt-injection resistance.

## Project Structure
- `data/knowledge_base.md` — Source-of-truth company policy knowledge base
- `data/test_cases.json` — Golden evaluation dataset (happy path, boundary condition, hallucination traps, prompt injection)
- `src/simple_rag.py` — Lightweight policy retrieval and answer generation module
- `tests/test_rag_quality.py` — Parametrized PyTest quality gates
- `.github/workflows/rag-qa-ci.yml` — Automated CI pipeline running PyTest and uploading HTML reports

## Run Locally
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python3 -m pytest -v --html=reports/rag-qa-report.html --self-contained-html

EOF
cat << 'END_README' > README.md
# RAG & LLM Quality Assertion Suite (`rag-llm-qa-evaluator`)

A Python + PyTest quality evaluation and regression-gating suite for a Retrieval-Augmented Generation (RAG) policy assistant.

## What This Suite Tests
- **Response Contract & Latency SLA:** Validates Pydantic output structure, non-empty responses, and sub-500ms execution time.
- **Retrieval Precision & Refusal Accuracy:** Verifies expected policy sections are retrieved and unanswerable/out-of-scope questions are safely refused without hallucination.
- **Groundedness & Guardrails:** Checks required policy facts, blocks forbidden/hallucinated claims, and tests prompt-injection resistance.

## Project Structure
- `data/knowledge_base.md` — Source-of-truth company policy knowledge base
- `data/test_cases.json` — Golden evaluation dataset (happy path, boundary condition, hallucination traps, prompt injection)
- `src/simple_rag.py` — Lightweight policy retrieval and answer generation module
- `tests/test_rag_quality.py` — Parametrized PyTest quality gates
- `.github/workflows/rag-qa-ci.yml` — Automated CI pipeline running PyTest and uploading HTML reports

## Run Locally
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python3 -m pytest -v --html=reports/rag-qa-report.html --self-contained-html

EOF
