"""
quiz_image_describer.py
=======================
Helper module for describing uploaded quiz screenshots and extracting
the correct/selected answer.

Two public entry-points
-----------------------
describe_image(payload)
    Returns a human-readable Spanish description of the quiz screenshot
    that includes the question title, the question text and all answer
    options.

answer_only(payload)
    Returns **only** the text of the correct / selected option – useful
    when the user asks "dame la respuesta nomás".

Both functions accept the same *payload* dict so callers can branch on
a flag without having to re-parse the data:

    payload = {
        "title":    str,            # e.g. "Pregunta 10"
        "question": str,            # question body
        "options":  list[str],      # list of option texts (in order)
        "answer":   int | str,      # 0-based index OR exact option text
                                    # of the correct / selected option
    }

If the answer field is an integer it is treated as a 0-based index into
*options*.  If it is a string it is matched literally (case-insensitive
prefix match) against the options list.

The module also exposes a small ``parse_text_block`` helper that converts
a plain-text representation of a quiz question (as returned by an OCR or
vision model) into the payload dict expected above.
"""

from __future__ import annotations

from typing import Union


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def describe_image(payload: dict) -> str:
    """Return a concise Spanish description of a quiz screenshot.

    Parameters
    ----------
    payload:
        A dict with keys ``title``, ``question``, ``options``, and
        ``answer`` (see module docstring for details).

    Returns
    -------
    str
        Multi-line Spanish description suitable for presenting to the user.
    """
    _validate_payload(payload)
    title = payload["title"]
    question = payload["question"]
    options = payload["options"]
    answer_idx = _resolve_answer_index(payload)

    lines = [
        f"**{title}**",
        "",
        question,
        "",
        "Opciones:",
    ]
    for i, opt in enumerate(options):
        marker = "✔" if i == answer_idx else "○"
        lines.append(f"  {marker} {opt}")

    return "\n".join(lines)


def answer_only(payload: dict) -> str:
    """Return only the correct/selected option text.

    Parameters
    ----------
    payload:
        A dict with keys ``title``, ``question``, ``options``, and
        ``answer`` (see module docstring for details).

    Returns
    -------
    str
        The text of the correct/selected option, bold-formatted.
    """
    _validate_payload(payload)
    answer_idx = _resolve_answer_index(payload)
    return f"**{payload['options'][answer_idx]}**"


# ---------------------------------------------------------------------------
# Helper / parsing utilities
# ---------------------------------------------------------------------------

def parse_text_block(text: str) -> dict:
    """Parse a plain-text quiz block into a payload dict.

    Expected format (flexible, line-based)::

        Pregunta 10
        ¿Qué necesita un administrador ...?
        Servidor TFTP
        Acceso a otro router
        Acceso físico al router   <- correct (mark with asterisk OR
        Cable cruzado                pass answer separately)

    The function attempts a best-effort parse; callers should validate
    the returned dict before using it.

    Parameters
    ----------
    text:
        Raw text extracted from a quiz screenshot.

    Returns
    -------
    dict
        Payload dict.  ``answer`` defaults to ``0`` if it cannot be
        determined from the text.
    """
    lines = [ln.strip() for ln in text.strip().splitlines() if ln.strip()]
    if not lines:
        raise ValueError("Empty text block")

    title = lines[0]

    # Heuristic: first non-title line that ends with "?" is the question.
    question = ""
    options: list[str] = []
    answer_idx = 0
    in_options = False
    for line in lines[1:]:
        if not in_options and line.endswith("?"):
            question = line
            in_options = True
            continue
        if in_options:
            # Lines marked with "*" at the start or end are the answer.
            if line.startswith("*") or line.endswith("*"):
                clean = line.strip("* ")
                answer_idx = len(options)
                options.append(clean)
            else:
                options.append(line)

    if not question:
        question = lines[1] if len(lines) > 1 else ""
        options = lines[2:]

    return {
        "title": title,
        "question": question,
        "options": options,
        "answer": answer_idx,
    }


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------

def _validate_payload(payload: dict) -> None:
    required = ("title", "question", "options", "answer")
    for key in required:
        if key not in payload:
            raise KeyError(f"payload is missing required key: '{key}'")
    if not isinstance(payload["options"], list) or not payload["options"]:
        raise ValueError("payload['options'] must be a non-empty list")


def _resolve_answer_index(payload: dict) -> int:
    """Return the 0-based index of the correct/selected option."""
    answer: Union[int, str] = payload["answer"]
    options: list[str] = payload["options"]

    if isinstance(answer, int):
        if not (0 <= answer < len(options)):
            raise IndexError(
                f"answer index {answer} is out of range for {len(options)} options"
            )
        return answer

    # String match – case-insensitive prefix
    answer_lower = answer.lower()
    for i, opt in enumerate(options):
        if opt.lower().startswith(answer_lower):
            return i

    # Exact substring fallback
    for i, opt in enumerate(options):
        if answer_lower in opt.lower():
            return i

    raise ValueError(f"Could not match answer '{answer}' to any option")
