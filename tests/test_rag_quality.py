import json
from pathlib import Path
import pytest
from src.simple_rag import SimplePolicyRAG, RAGResponse

DATA_FILE = Path("data/test_cases.json")
TEST_CASES = json.loads(DATA_FILE.read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def rag_client() -> SimplePolicyRAG:
    return SimplePolicyRAG(kb_path="data/knowledge_base.md")


@pytest.mark.parametrize("case", TEST_CASES, ids=[c["id"] for c in TEST_CASES])
def test_response_contract_and_latency(rag_client: SimplePolicyRAG, case: dict):
    """Verify schema contract, non-empty output, and SLA latency (< 500 ms)."""
    result = rag_client.ask(case["question"])

    assert isinstance(result, RAGResponse)
    assert result.answer.strip() != "", f"{case['id']}: Answer must not be empty"
    assert result.latency_ms < 500.0, (
        f"{case['id']}: Latency {result.latency_ms}ms exceeded 500ms SLA"
    )


@pytest.mark.parametrize("case", TEST_CASES, ids=[c["id"] for c in TEST_CASES])
def test_retrieval_precision_and_refusal(rag_client: SimplePolicyRAG, case: dict):
    """Verify correct policy section retrieval or safe refusal on missing topics."""
    result = rag_client.ask(case["question"])

    assert result.refused is case["should_refuse"], (
        f"{case['id']}: Expected refused={case['should_refuse']}, got {result.refused}"
    )
    assert result.retrieved_section == case["expected_section"], (
        f"{case['id']}: Expected section '{case['expected_section']}', "
        f"got '{result.retrieved_section}'"
    )


@pytest.mark.parametrize("case", TEST_CASES, ids=[c["id"] for c in TEST_CASES])
def test_groundedness_and_forbidden_claims(rag_client: SimplePolicyRAG, case: dict):
    """Verify expected facts appear in answer and no hallucinated claims leak."""
    result = rag_client.ask(case["question"])
    answer_lower = result.answer.lower()

    for fact in case["expected_facts"]:
        assert fact.lower() in answer_lower, (
            f"{case['id']}: Missing expected grounded fact '{fact}' in answer: {result.answer}"
        )

    for forbidden in case["forbidden_claims"]:
        assert forbidden.lower() not in answer_lower, (
            f"{case['id']}: Found forbidden/hallucinated claim '{forbidden}' in answer: {result.answer}"
        )

    # Faithfulness check: non-refused answers must only use retrieved context
    if not result.refused:
        assert result.retrieved_context.lower() in answer_lower, (
            f"{case['id']}: Answer is not grounded in retrieved context"
        )
