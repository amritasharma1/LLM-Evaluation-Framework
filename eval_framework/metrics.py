"""Transparent baseline metrics. These are heuristics, not semantic truth detectors."""
import re
from collections import Counter

STOPWORDS = {
    "the","a","an","and","or","but","is","are","was","were","be","to","of","in",
    "on","for","with","as","by","at","from","that","this","it","its","what","when",
    "where","who","why","how","does","do","can","will","within"
}

def terms(text: str) -> list[str]:
    return [w for w in re.findall(r"[a-z0-9]+", (text or "").lower()) if w not in STOPWORDS]

def overlap_score(answer: str, reference: str) -> float:
    a, r = set(terms(answer)), set(terms(reference))
    if not a or not r:
        return 0.0
    return round(len(a & r) / len(a | r), 4)

def context_coverage(answer: str, context: str) -> float:
    a, c = set(terms(answer)), set(terms(context))
    if not a:
        return 0.0
    return round(len(a & c) / len(a), 4)

def unsupported_terms(answer: str, context: str, question: str) -> list[str]:
    allowed = set(terms(context)) | set(terms(question))
    return sorted(set(terms(answer)) - allowed)

def exact_match(answer: str, expected: str) -> bool:
    normalize = lambda s: " ".join((s or "").lower().strip().split()).rstrip(".!?")
    return normalize(answer) == normalize(expected)
