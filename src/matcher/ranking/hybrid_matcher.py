"""Explainable hybrid ranker: skill coverage, TF-IDF similarity and experience."""
import json
from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from matcher.taxonomy.normalizer import extract_skills

CONFIG_PATH = Path(__file__).resolve().parents[3] / "config" / "ranking.json"


def load_config(path=CONFIG_PATH):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def _coverage(wanted, have):
    # nothing asked means nothing is missing
    return len(wanted & have) / len(wanted) if wanted else 1.0


def _canonical(skills):
    """Job skills go through the same taxonomy as resumes; unknown ones are kept."""
    found = set()
    for skill in skills:
        found.update(extract_skills(skill)["canonical_skills"] or [skill.lower()])
    return found


def text_similarities(job_text, resumes):
    matrix = TfidfVectorizer(sublinear_tf=True).fit_transform([job_text, *resumes])
    return [min(1.0, max(0.0, float(v))) for v in cosine_similarity(matrix[0], matrix[1:])[0]]


def score_candidate(job, candidate, similarity, config=None):
    config = config or load_config()
    weights, cap = config["weights"], config["cap"]
    have = set(extract_skills(candidate["resume_text"])["canonical_skills"])
    required = _canonical(job["required_skills"])
    min_years = job.get("min_years", 0)
    parts = {
        "mandatory": _coverage(required, have),
        "preferred": _coverage(_canonical(job["preferred_skills"]), have),
        "text": similarity,
        "experience": min(1.0, candidate["years_exp"] / min_years) if min_years else 1.0,
    }
    breakdown = {name: round(weights[name] * value * 100, 2) for name, value in parts.items()}
    score = sum(breakdown.values())
    capped = parts["mandatory"] < cap["min_mandatory_coverage"] and score > cap["max_score"]
    if capped:
        score = cap["max_score"]
    return {
        "candidate_id": candidate["candidate_id"],
        "score": round(min(100.0, max(0.0, score)), 2),
        "matched_required": sorted(required & have),
        "missing_required": sorted(required - have),
        "score_breakdown": breakdown,
        "capped": capped,
    }


def rank(job, candidates, config=None):
    config = config or load_config()
    sims = text_similarities(job["description"], [c["resume_text"] for c in candidates])
    results = [score_candidate(job, c, s, config) for c, s in zip(candidates, sims)]
    return sorted(results, key=lambda r: (-r["score"], r["candidate_id"]))
