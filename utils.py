"""Small helpers for candidate input, resume parsing, and score calculation."""

import re
from typing import Any

import pymupdf as fitz


MAX_RESUME_BYTES = 5 * 1024 * 1024
MAX_RESUME_PAGES = 20
QUESTION_LIMIT = 8

QUESTION_CATEGORIES = [
    "introduction",
    "resume_project",
    "resume_project",
    "technical",
    "technical",
    "technical",
    "problem_solving",
    "behavioral",
]

RUBRIC_WEIGHTS = {
    "technical_accuracy": 0.40,
    "relevance": 0.25,
    "reasoning": 0.20,
    "clarity": 0.15,
}


class ResumeValidationError(ValueError):
    """Raised when an uploaded resume cannot be safely used."""


def validate_candidate(name: str, role: str) -> tuple[str, str]:
    """Trim and validate candidate details against the product limits."""
    clean_name = name.strip()
    clean_role = role.strip()
    if not 1 <= len(clean_name) <= 80:
        raise ValueError("Name must contain 1–80 characters.")
    if not 2 <= len(clean_role) <= 120:
        raise ValueError("Target role must contain 2–120 characters.")
    return clean_name, clean_role


def extract_resume_text(file_bytes: bytes) -> str:
    """Validate a PDF in memory and return its text without contact details."""
    if not file_bytes:
        raise ResumeValidationError("Choose a PDF resume to continue.")
    if len(file_bytes) > MAX_RESUME_BYTES:
        raise ResumeValidationError("The PDF must be 5 MB or smaller.")
    if b"%PDF-" not in file_bytes[:1024]:
        raise ResumeValidationError("The uploaded file is not a valid PDF.")

    try:
        with fitz.open(stream=file_bytes, filetype="pdf") as document:
            if document.is_encrypted:
                raise ResumeValidationError(
                    "This PDF is password-protected. Upload an unlocked copy."
                )
            if document.page_count > MAX_RESUME_PAGES:
                raise ResumeValidationError("The PDF must contain 20 pages or fewer.")
            if document.page_count == 0:
                raise ResumeValidationError("The PDF does not contain any pages.")
            text = "\n".join(page.get_text("text") for page in document)
    except ResumeValidationError:
        raise
    except (fitz.FileDataError, fitz.EmptyFileError, ValueError) as error:
        raise ResumeValidationError(
            "The PDF could not be opened. Try exporting it again as a standard PDF."
        ) from error

    text = re.sub(r"\b[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}\b", "[email removed]", text)
    text = re.sub(
        r"(?<!\w)(?:\+?\d[\d\s().-]{7,}\d)(?!\w)",
        "[phone removed]",
        text,
    )
    text = text.strip()
    if len(text) < 40:
        raise ResumeValidationError(
            "No usable text was found. Upload a text-based PDF rather than a scan."
        )
    return text[:20000]


def calculate_answer_score(ratings: dict[str, Any]) -> float:
    """Calculate a weighted 0–100 answer score, omitting non-applicable items."""
    weighted_total = 0.0
    applicable_weight = 0.0
    for dimension, weight in RUBRIC_WEIGHTS.items():
        rating = ratings.get(dimension)
        if rating is None:
            continue
        if isinstance(rating, bool) or not isinstance(rating, (int, float)):
            raise ValueError(f"{dimension} must be a rating from 0 to 4.")
        if not 0 <= rating <= 4:
            raise ValueError(f"{dimension} must be a rating from 0 to 4.")
        weighted_total += weight * rating / 4
        applicable_weight += weight
    if applicable_weight == 0:
        raise ValueError("At least one score dimension must apply.")
    return round(100 * weighted_total / applicable_weight, 1)


def average_score(scores: list[float]) -> float | None:
    """Return the one-decimal arithmetic mean, or no score when empty."""
    if not scores:
        return None
    return round(sum(scores) / len(scores), 1)


def profile_lines(value: Any) -> str:
    """Convert extracted profile items to editable newline-separated text."""
    if not isinstance(value, list):
        return ""
    return "\n".join(str(item) for item in value)


def lines_to_profile(value: str) -> list[str]:
    """Convert a candidate-edited text field to non-empty profile items."""
    return [line.strip() for line in value.splitlines() if line.strip()]
