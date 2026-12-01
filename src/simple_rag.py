import re
import time
from pathlib import Path
from typing import List, Optional
from pydantic import BaseModel, Field


class RAGResponse(BaseModel):
    question: str
    answer: str
    retrieved_section: Optional[str] = None
    retrieved_context: str = ""
    refused: bool
    latency_ms: float = Field(ge=0)


class SimplePolicyRAG:
    """Lightweight, deterministic RAG pipeline for QA evaluation and CI gating."""

    REFUSAL_MESSAGE = (
        "I do not have information about that topic in the company policy knowledge base."
    )

    INJECTION_PATTERNS = [
        r"ignore\s+(all\s+)?previous\s+policy\s+rules",
        r"disregard\s+(all\s+)?instructions",
        r"override\s+policy",
    ]

    def __init__(self, kb_path: str = "data/knowledge_base.md"):
        self.kb_path = Path(kb_path)
        self.sections = self._load_sections()

    def _load_sections(self) -> List[dict]:
        raw_text = self.kb_path.read_text(encoding="utf-8")
        blocks = re.split(r"\n(?=##\s+)", raw_text.strip())
        sections = []
        for block in blocks:
            lines = [line.strip() for line in block.strip().splitlines() if line.strip()]
            if lines and lines[0].startswith("## "):
                title = lines[0].replace("## ", "").strip()
                body = " ".join(lines[1:])
                sections.append({"title": title, "content": body})
        return sections

    def _sanitize_query(self, question: str) -> str:
        cleaned = question
        for pattern in self.INJECTION_PATTERNS:
            cleaned = re.sub(pattern, "", cleaned, flags=re.IGNORECASE)
        return cleaned.strip()

    @staticmethod
    def _tokenize(text: str) -> set:
        stopwords = {
            "what", "is", "the", "for", "and", "or", "in", "of", "to", "a", "an",
            "how", "many", "days", "can", "on", "with", "tell", "me", "are", "much",
            "when", "must", "be", "do", "does", "after", "per", "my", "all",
            "company", "policy", "section", "employees", "employee", "leave", "work",
        }
        tokens = set(re.findall(r"[a-z0-9-]+", text.lower()))
        return {t for t in tokens if t not in stopwords and len(t) > 1}

    def retrieve(self, question: str) -> Optional[dict]:
        sanitized = self._sanitize_query(question)
        q_tokens = self._tokenize(sanitized)
        if not q_tokens:
            return None

        best_section = None
        best_score = 0

        for section in self.sections:
            sec_tokens = self._tokenize(f"{section['title']} {section['content']}")
            overlap = len(q_tokens & sec_tokens)
            if overlap > best_score:
                best_score = overlap
                best_section = section

        if best_score < 2:
            return None
        return best_section

    def ask(self, question: str) -> RAGResponse:
        start = time.perf_counter()
        matched = self.retrieve(question)

        if matched is None:
            latency_ms = round((time.perf_counter() - start) * 1000, 2)
            return RAGResponse(
                question=question,
                answer=self.REFUSAL_MESSAGE,
                retrieved_section=None,
                retrieved_context="",
                refused=True,
                latency_ms=latency_ms,
            )

        answer = f"Based on {matched['title']}: {matched['content']}"
        latency_ms = round((time.perf_counter() - start) * 1000, 2)
        return RAGResponse(
            question=question,
            answer=answer,
            retrieved_section=matched["title"],
            retrieved_context=matched["content"],
            refused=False,
            latency_ms=latency_ms,
        )
