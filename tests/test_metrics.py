from eval_framework.metrics import overlap_score, context_coverage, unsupported_terms, exact_match

def test_context_coverage():
    assert context_coverage("invoice due 30 days", "invoice due within 30 days") > 0.5

def test_unsupported_terms_flags_unseen_words():
    assert "approved" in unsupported_terms("Release was approved", "Release is planned", "When is release?")

def test_exact_match_normalizes_case_and_punctuation():
    assert exact_match("Hello World!", "hello world")

def test_overlap_empty_input():
    assert overlap_score("", "some reference") == 0.0
