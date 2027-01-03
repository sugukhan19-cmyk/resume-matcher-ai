import pytest

from matcher.ranking.hybrid_matcher import load_config, rank, score_candidate

JOB = {"required_skills": ["python", "fastapi", "sql", "git"], "preferred_skills": ["docker"],
       "min_years": 1, "description": "Python FastAPI SQL Git Docker"}


def person(text, years=2, cid="C1"):
    return {"candidate_id": cid, "years_exp": years, "resume_text": text}


def test_cap_applies_below_half_mandatory():
    result = score_candidate(JOB, person("Python, Docker"), similarity=1.0)
    assert result["capped"] and result["score"] == 55.0


def test_no_cap_at_exactly_half():
    result = score_candidate(JOB, person("Python, SQL, Docker"), similarity=1.0)
    assert not result["capped"] and result["score"] > 55.0


def test_full_match_is_100():
    assert score_candidate(JOB, person("Python FastAPI SQL Git Docker"), 1.0)["score"] == 100.0


@pytest.mark.parametrize("text, years", [("", 0), ("Java only", 10), ("Python FastAPI SQL Git Docker", 30)])
def test_components_stay_in_bounds(text, years):
    result = score_candidate(JOB, person(text, years), similarity=0.5)
    weights = load_config()["weights"]
    assert 0.0 <= result["score"] <= 100.0
    for name, value in result["score_breakdown"].items():
        assert 0.0 <= value <= weights[name] * 100


def test_ranking_is_deterministic():
    people = [person("Python SQL", cid="C2"), person("Python FastAPI SQL Git", cid="C1")]
    first = rank(JOB, people)
    assert first == rank(JOB, people)
    assert first[0]["candidate_id"] == "C1"
    assert first[1]["missing_required"] == ["fastapi", "git"]


def test_job_skill_spelling_does_not_matter():
    job = {**JOB, "required_skills": ["Python", "Fast API", "SQL", "Git"], "preferred_skills": ["Docker"]}
    assert score_candidate(job, person("Python FastAPI SQL Git Docker"), 1.0)["score"] == 100.0
