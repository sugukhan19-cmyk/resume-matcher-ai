import csv
import random
from datetime import datetime, timedelta
from pathlib import Path

SEED = 42
START = datetime(2026, 6, 28)
END = datetime(2026, 12, 28)  # fixed date, so output never changes
OUT_DIR = Path(__file__).resolve().parents[2] / "data" / "synthetic"

# one skill, many spellings
SKILLS = {
    "python": ["Python", "python", "Python3"],
    "nodejs": ["Node.js", "NodeJS", "node js"],
    "javascript": ["JavaScript", "javascript", "JS"],
    "react": ["React", "ReactJS", "React.js"],
    "sql": ["SQL", "sql"],
    "django": ["Django", "django"],
    "html": ["HTML", "html5"],
    "css": ["CSS", "css3"],
    "ml": ["Machine Learning", "ML"],
    "git": ["Git", "git"],
    "docker": ["Docker", "docker"],
    "fastapi": ["FastAPI", "fast api"],
}
CITIES = ["Gilgit", "Skardu", "Islamabad", "Lahore", "Karachi", "Peshawar"]
TITLES = ["Python Developer", "Web Developer", "ML Engineer",
          "Backend Developer", "Frontend Developer"]


def make_candidates(rng, n=300):
    rows = []
    for i in range(1, n + 1):
        years = rng.choices(range(11), weights=[20, 14, 12, 11, 10, 9, 8, 6, 4, 3, 3])[0]
        skills = rng.sample(list(SKILLS), rng.randint(3, 7))
        raw = [rng.choice(SKILLS[s]) for s in skills]
        city = rng.choice(CITIES)
        level = "Fresh graduate" if years == 0 else f"Professional with {years} years of experience"
        rows.append({
            "candidate_id": f"C{i:04d}",
            "city": city,
            "years_exp": years,
            "raw_skills": ";".join(raw),
            "resume_text": f"{level} from {city}. Skills: {', '.join(raw)}.",
        })
    return rows


def make_jobs(rng, n=60):
    rows = []
    for i in range(n):
        picked = rng.sample(list(SKILLS), 6)
        created = START + timedelta(days=i * 180 // (n - 1), hours=rng.randint(0, 23))
        rows.append({
            "job_id": f"J{i + 1:03d}",
            "title": rng.choice(TITLES),
            "required_skills": ";".join(rng.choice(SKILLS[s]) for s in picked[:4]),
            "preferred_skills": ";".join(rng.choice(SKILLS[s]) for s in picked[4:]),
            "created_at": created.isoformat(),
        })
    return rows


def canonical(text):
    lookup = {alias: name for name, aliases in SKILLS.items() for alias in aliases}
    return {lookup[item] for item in text.split(";")}


def make_applications(rng, candidates, jobs, n=1200):
    pairs = [(c, j) for c in candidates for j in jobs]
    rows = []
    for cand, job in rng.sample(pairs, n):  # no duplicate applications
        have = canonical(cand["raw_skills"])
        required = canonical(job["required_skills"])
        preferred = canonical(job["preferred_skills"])
        chance = (0.05
                  + 0.60 * len(have & required) / len(required)
                  + 0.15 * len(have & preferred) / len(preferred)
                  + 0.02 * min(cand["years_exp"], 5))
        created = datetime.fromisoformat(job["created_at"])
        gap = int((END - created).total_seconds())
        rows.append({
            "candidate_id": cand["candidate_id"],
            "job_id": job["job_id"],
            "applied_at": (created + timedelta(seconds=rng.randint(0, gap))).isoformat(),
            "shortlisted": int(rng.random() < chance),
        })
    return rows


def write_csv(path, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys(), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def generate(out_dir=OUT_DIR, seed=SEED):
    rng = random.Random(seed)
    candidates = make_candidates(rng)
    jobs = make_jobs(rng)
    applications = make_applications(rng, candidates, jobs)

    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    write_csv(out_dir / "candidates.csv", candidates)
    write_csv(out_dir / "jobs.csv", jobs)
    write_csv(out_dir / "applications.csv", applications)
    return candidates, jobs, applications


if __name__ == "__main__":
    c, j, a = generate()
    print(f"Candidates: {len(c)}, Jobs: {len(j)}, Applications: {len(a)}")