from datetime import datetime

from matcher.data_gen import generate


def test_row_counts(tmp_path):
    candidates, jobs, applications = generate(tmp_path)
    assert (len(candidates), len(jobs), len(applications)) == (300, 60, 1200)


def test_same_output_every_run(tmp_path):
    generate(tmp_path / "a")
    generate(tmp_path / "b")
    for name in ["candidates.csv", "jobs.csv", "applications.csv"]:
        assert (tmp_path / "a" / name).read_bytes() == (tmp_path / "b" / name).read_bytes()


def test_experience_levels(tmp_path):
    candidates, _, _ = generate(tmp_path)
    years = {c["years_exp"] for c in candidates}
    assert 0 in years
    assert max(years) >= 5


def test_skill_variations(tmp_path):
    candidates, _, _ = generate(tmp_path)
    skills = {s for c in candidates for s in c["raw_skills"].split(";")}
    assert {"Python", "python", "Node.js", "NodeJS"} <= skills


def test_applications_are_valid(tmp_path):
    _, jobs, applications = generate(tmp_path)
    created = {j["job_id"]: j["created_at"] for j in jobs}
    pairs = {(a["candidate_id"], a["job_id"]) for a in applications}
    assert len(pairs) == len(applications)
    for a in applications:
        assert a["shortlisted"] in (0, 1)
        assert a["applied_at"] >= created[a["job_id"]]


def test_jobs_span_six_months(tmp_path):
    _, jobs, _ = generate(tmp_path)
    dates = [datetime.fromisoformat(j["created_at"]) for j in jobs]
    assert (max(dates) - min(dates)).days >= 175