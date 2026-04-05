"""
tests/test_quiz_image_describer.py
===================================
Unit tests for quiz_image_describer.py covering:

1. describe_image  – full description mode
2. answer_only     – short-answer mode ("dame la respuesta nomás")
3. parse_text_block – plain-text → payload helper
4. Edge-case validation (missing keys, bad index, string matching)

Fixture
-------
The representative fixture is based on **Pregunta 10**, a networking
multiple-choice question about what an administrator needs to reset a
forgotten router password.  The four options are:

    0  Servidor TFTP
    1  Acceso a otro router
    2  Acceso físico al router   ← correct answer
    3  Cable cruzado
"""

import sys
import os
import pytest

# Make the repo root importable regardless of how pytest is invoked.
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from quiz_image_describer import (
    answer_only,
    describe_image,
    parse_text_block,
    _resolve_answer_index,
)

# ---------------------------------------------------------------------------
# Shared fixture payload (Pregunta 10)
# ---------------------------------------------------------------------------

PREGUNTA_10 = {
    "title": "Pregunta 10",
    "question": (
        "¿Qué necesita un administrador para poder restablecer "
        "una contraseña olvidada del router?"
    ),
    "options": [
        "Servidor TFTP",
        "Acceso a otro router",
        "Acceso físico al router",
        "Cable cruzado",
    ],
    "answer": 2,  # "Acceso físico al router"
}


# ---------------------------------------------------------------------------
# describe_image tests
# ---------------------------------------------------------------------------

class TestDescribeImage:
    def test_title_in_output(self):
        output = describe_image(PREGUNTA_10)
        assert "Pregunta 10" in output

    def test_question_in_output(self):
        output = describe_image(PREGUNTA_10)
        assert "contraseña olvidada del router" in output

    def test_all_four_options_present(self):
        output = describe_image(PREGUNTA_10)
        for opt in PREGUNTA_10["options"]:
            assert opt in output, f"Option '{opt}' not found in description"

    def test_correct_option_marked(self):
        output = describe_image(PREGUNTA_10)
        # The correct option should have the ✔ marker; others should not.
        lines = output.splitlines()
        correct_line = next(ln for ln in lines if "Acceso físico al router" in ln)
        assert "✔" in correct_line

    def test_incorrect_options_not_marked(self):
        output = describe_image(PREGUNTA_10)
        lines = output.splitlines()
        for opt in ["Servidor TFTP", "Acceso a otro router", "Cable cruzado"]:
            line = next(ln for ln in lines if opt in ln)
            assert "✔" not in line

    def test_answer_as_string_index(self):
        payload = {**PREGUNTA_10, "answer": "Acceso físico"}
        output = describe_image(payload)
        assert "Acceso físico al router" in output

    def test_missing_key_raises(self):
        bad = {k: v for k, v in PREGUNTA_10.items() if k != "title"}
        with pytest.raises(KeyError):
            describe_image(bad)

    def test_empty_options_raises(self):
        bad = {**PREGUNTA_10, "options": []}
        with pytest.raises(ValueError):
            describe_image(bad)


# ---------------------------------------------------------------------------
# answer_only tests  ("dame la respuesta namas")
# ---------------------------------------------------------------------------

class TestAnswerOnly:
    def test_returns_only_correct_option(self):
        result = answer_only(PREGUNTA_10)
        assert result == "**Acceso físico al router**"

    def test_does_not_contain_other_options(self):
        result = answer_only(PREGUNTA_10)
        for opt in ["Servidor TFTP", "Acceso a otro router", "Cable cruzado"]:
            assert opt not in result

    def test_does_not_contain_question(self):
        result = answer_only(PREGUNTA_10)
        assert "contraseña" not in result

    def test_answer_by_string_prefix(self):
        payload = {**PREGUNTA_10, "answer": "acceso físico"}
        result = answer_only(payload)
        assert "Acceso físico al router" in result

    def test_answer_index_zero(self):
        payload = {**PREGUNTA_10, "answer": 0}
        result = answer_only(payload)
        assert result == "**Servidor TFTP**"

    def test_answer_index_last(self):
        payload = {**PREGUNTA_10, "answer": 3}
        result = answer_only(payload)
        assert result == "**Cable cruzado**"

    def test_out_of_range_index_raises(self):
        bad = {**PREGUNTA_10, "answer": 99}
        with pytest.raises(IndexError):
            answer_only(bad)

    def test_unmatched_string_raises(self):
        bad = {**PREGUNTA_10, "answer": "Opción inexistente"}
        with pytest.raises(ValueError):
            answer_only(bad)


# ---------------------------------------------------------------------------
# parse_text_block tests
# ---------------------------------------------------------------------------

PREGUNTA_10_TEXT = """\
Pregunta 10
¿Qué necesita un administrador para poder restablecer una contraseña olvidada del router?
Servidor TFTP
Acceso a otro router
*Acceso físico al router*
Cable cruzado
"""


class TestParseTextBlock:
    def test_title_parsed(self):
        payload = parse_text_block(PREGUNTA_10_TEXT)
        assert payload["title"] == "Pregunta 10"

    def test_question_parsed(self):
        payload = parse_text_block(PREGUNTA_10_TEXT)
        assert "contraseña olvidada del router" in payload["question"]

    def test_four_options_parsed(self):
        payload = parse_text_block(PREGUNTA_10_TEXT)
        assert len(payload["options"]) == 4

    def test_option_texts(self):
        payload = parse_text_block(PREGUNTA_10_TEXT)
        assert "Acceso físico al router" in payload["options"]
        assert "Servidor TFTP" in payload["options"]

    def test_correct_answer_detected(self):
        payload = parse_text_block(PREGUNTA_10_TEXT)
        assert payload["options"][payload["answer"]] == "Acceso físico al router"

    def test_empty_text_raises(self):
        with pytest.raises(ValueError):
            parse_text_block("")

    def test_parsed_payload_works_with_describe_image(self):
        payload = parse_text_block(PREGUNTA_10_TEXT)
        output = describe_image(payload)
        assert "Pregunta 10" in output
        assert "Acceso físico al router" in output

    def test_parsed_payload_works_with_answer_only(self):
        payload = parse_text_block(PREGUNTA_10_TEXT)
        result = answer_only(payload)
        assert "Acceso físico al router" in result


# ---------------------------------------------------------------------------
# _resolve_answer_index edge cases
# ---------------------------------------------------------------------------

class TestResolveAnswerIndex:
    def test_integer_zero(self):
        assert _resolve_answer_index({**PREGUNTA_10, "answer": 0}) == 0

    def test_integer_last(self):
        assert _resolve_answer_index({**PREGUNTA_10, "answer": 3}) == 3

    def test_exact_string_match(self):
        idx = _resolve_answer_index({**PREGUNTA_10, "answer": "Acceso físico al router"})
        assert idx == 2

    def test_prefix_string_match(self):
        idx = _resolve_answer_index({**PREGUNTA_10, "answer": "Acceso físico"})
        assert idx == 2

    def test_case_insensitive_match(self):
        idx = _resolve_answer_index({**PREGUNTA_10, "answer": "ACCESO FÍSICO"})
        assert idx == 2

    def test_substring_fallback(self):
        idx = _resolve_answer_index({**PREGUNTA_10, "answer": "físico"})
        assert idx == 2
