"""The 100k suite builder: the metalmath fill, the answer-number coercion, and the pool cleaning. No network.

clean_pool's decontamination is already pinned by test_data.py; these tests exercise it through the builder."""
import importlib.util
import json
from pathlib import Path

import pytest

from qwen4lab.data import (_answer_number, norm_aqua, norm_mawps, norm_metalmath, norm_svamp, text_hash)

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("build_eval_100k", ROOT / "scripts/build_eval_100k.py")
be = importlib.util.module_from_spec(spec)
spec.loader.exec_module(be)


def _mm(i, category, answer=None):
    """A MetaMathQA-shaped pool row as clean_pool sees it after normalisation."""
    return {"id": f"metalmath-{i}", "source": "metalmath", "category": category, "difficulty": "unknown",
            "kind": "math", "problem": f"Problem {i}", "choices": None, "solution": None,
            "verified": True, "answer": str(answer if answer is not None else 42)}


def test_fill_metalmath_is_exact_and_deterministic():
    pool = [_mm(i, "a") for i in range(50)] + [_mm(100 + i, "b") for i in range(30)]
    fill = be.fill_metalmath(pool, 40, seed=3407)
    assert len(fill) == 40
    again = be.fill_metalmath(pool, 40, seed=3407)
    assert [r["id"] for r in fill] == [r["id"] for r in again]
    assert len([r for r in fill if r["category"] == "a"]) >= 1 and len([r for r in fill if r["category"] == "b"]) >= 1


def test_fill_metalmath_needs_a_big_enough_pool():
    pool = [_mm(i, "a") for i in range(10)]
    with pytest.raises(SystemExit, match="suite would be short"):
        be.fill_metalmath(pool, 40, seed=3407)


def test_answer_number_coercion():
    assert _answer_number("145") == 145.0          # SVAMP stores its Answer column as a string
    assert _answer_number("145.0") == 145.0
    assert _answer_number(3) == 3.0
    assert _answer_number(2.5) == 2.5
    assert _answer_number("-7") == -7.0
    assert _answer_number("1,072") is None         # thousands separators are not a number
    assert _answer_number("") is None
    assert _answer_number("answer") is None
    assert _answer_number(True) is None            # bool is an int subclass
    assert _answer_number(None) is None


def test_norm_svamp_accepts_string_answers():
    row = {"ID": "1", "Body": "A farmer has 145 eggs.", "Question": "How many do they have?",
           "Answer": "145", "Type": "Common-Divison"}
    ex = norm_svamp(row, 0)
    assert ex is not None and ex["answer"] == "145" and ex["category"] == "common_division"
    bad = norm_svamp(dict(row, Answer="many"), 0)
    assert bad is None


def test_norm_mawps_and_aqua_and_metalmath():
    mawps = norm_mawps({"id": "mawps__12", "question": "Q?", "result_float": 3.5}, 0)
    assert mawps["answer"] == "3.5" and mawps["id"] == "mawps-12"
    assert norm_mawps({"id": "mawps__12", "question": "Q?", "result_float": True}, 0) is None
    aqua = norm_aqua({"question": "Q?", "options": ["A) 21", "B) 28", "C) 35", "D) 42", "E) 49"],
                      "correct": "C", "rationale": "r"}, 0, "test")
    assert aqua["answer"] == "C" and aqua["choices"] == ["21", "28", "35", "42", "49"] and aqua["kind"] == "choice"
    assert norm_aqua({"question": "Q?", "options": ["21", "28"], "correct": "A"}, 0, "test") is None
    mm = norm_metalmath({"query": "Q?", "response": "Solve. The answer is: 7."}, 0)
    assert mm["answer"] == "7" and mm["id"] == "metalmath-0"
    assert norm_metalmath({"query": "Q?", "response": "no answer here"}, 0) is None


def test_clean_pool_drops_test_overlap_and_suite_duplicates():
    # the same 19-word test problem as in test_data.py: an exact repeat, a 13-word overlap, and a
    # problem the suite already holds (its hash is in `seen`)
    long_test = "A train leaves the station at noon traveling east at sixty miles per hour while another one leaves later"
    test_sets = {"gsm8k": [{"problem": long_test, "id": "gsm8k-test-0"}]}
    exs = [
        {"problem": long_test, "id": "pool-exact"},                                # exact test problem
        {"problem": "Q: " + long_test + " and then stops.", "id": "pool-ngram"},    # 13-word overlap
        {"problem": long_test + " and then stops.", "id": "pool-in-suite"},         # exact, and seen hash
        {"problem": "An unrelated clean problem about apples", "id": "pool-clean"},
    ]
    # the clean problem's hash is in `seen` too, so the suite keeps it: kept, cross-filtered, is empty
    seen = ({text_hash(r["problem"]) for r in test_sets["gsm8k"]}
            | {text_hash("An unrelated clean problem about apples")})
    kept, stats = be.clean_pool(exs, test_sets, seen)
    assert kept == []
    assert stats["shared_ngram_or_exact"] == 3 and stats["exact_test_problem"] == 1
    assert stats["already_in_suite"] == 1 and stats["remaining"] == 0


def test_clean_pool_keeps_a_pool_already_in_the_suite():
    tests = {"gsm8k": [{"problem": "Other test problem", "id": "gsm8k-test-0"}]}
    seen = {text_hash("Unique")}
    kept, stats = be.clean_pool([{"problem": "Unique", "id": "dup"}], tests, seen)
    assert kept == [] and stats["already_in_suite"] == 1 and stats["remaining"] == 0


def test_sha256_file_matches_hashlib():
    import hashlib
    path = Path("/tmp/eval100k_sha.txt")
    path.write_text("x\n" * 1000)
    assert be.sha256_file(path) == hashlib.sha256(path.read_bytes()).hexdigest()
