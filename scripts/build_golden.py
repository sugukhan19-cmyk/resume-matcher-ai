"""Builds the synthetic golden set. Labels follow the written rubric, not human review."""
import json
import random
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "eval" / "golden_v1.jsonl"

# title, primary, other required, preferred, unrelated stack
JOBS = [
    ("Junior Python Backend Developer", "Python", ["FastAPI", "SQL", "Git"], ["Docker", "AWS"], ["Java", "Spring Boot", "MySQL"]),
    ("Django Developer", "Python", ["Django", "PostgreSQL", "Git"], ["Redis", "Docker"], ["PHP", "Laravel", "MySQL"]),
    ("API Engineer", "Node.js", ["Express.js", "MongoDB", "REST API"], ["Docker", "TypeScript"], ["C#", ".NET", "SQL"]),
    ("ML Engineer", "Python", ["scikit-learn", "pandas", "SQL"], ["Docker", "FastAPI"], ["MATLAB", "Excel", "Tableau"]),
    ("Deep Learning Engineer", "PyTorch", ["Python", "NumPy", "Deep Learning"], ["OpenCV", "Docker"], ["Power BI", "SQL", "Tableau"]),
    ("NLP Engineer", "Python", ["NLP", "PyTorch", "Git"], ["LLM", "FastAPI"], ["JavaScript", "React", "CSS"]),
    ("React Developer", "React", ["JavaScript", "HTML", "CSS"], ["TypeScript", "Git"], ["Angular", "Java", "Bootstrap"]),
    ("Vue Developer", "Vue.js", ["JavaScript", "CSS", "REST API"], ["Tailwind", "Git"], ["Flutter", "Dart", "Kotlin"]),
    ("Next.js Developer", "Next.js", ["React", "TypeScript", "CSS"], ["GraphQL", "Tailwind"], ["PHP", "Bootstrap", "MySQL"]),
    ("Data Analyst", "SQL", ["Power BI", "MS Excel", "Python"], ["Tableau", "pandas"], ["HTML", "CSS", "JavaScript"]),
    ("Data Engineer", "Python", ["Apache Spark", "SQL", "Airflow"], ["AWS", "Docker"], ["Swift", "Kotlin", "Dart"]),
    ("BI Developer", "Tableau", ["SQL", "MS Excel", "PostgreSQL"], ["Power BI", "Python"], ["Go", "Kubernetes", "Terraform"]),
]


def build(seed=42):
    rng = random.Random(seed)
    rows = []
    for j, (title, primary, others, preferred, wrong) in enumerate(JOBS, 1):
        required = [primary, *others]
        job = {"job_id": f"G{j:02d}", "title": title, "required_skills": required,
               "preferred_skills": preferred, "min_years": 1,
               "description": f"{title}. Required: {', '.join(required)}. Preferred: {', '.join(preferred)}."}
        # (label, skills, years, extra text)
        profiles = [
            (3, required + preferred[:1], 2, "Deployed a real project used by a client."),
            (3, required, 1, "One year of work experience."),
            (2, [primary, *others[:2]], 2, "Built several projects."),
            (2, [primary, *others[1:], preferred[0]], 1, ""),
            (2, required, 0, "Fresh graduate with coursework only."),
            (1, [primary], 0, "Fresh graduate."),
            (1, [primary], 3, "Worked in a different kind of role."),
            (0, wrong, 3, f"{title} title in a previous company."),
            (0, wrong + preferred, 2, f"Looking for {title} jobs. Team player."),
            (0, others + preferred, 4, f"Senior {title} mentor. Deployed many projects."),
        ]
        for k, (label, skills, years, extra) in enumerate(profiles, 1):
            shown = rng.sample(skills, len(skills))
            candidate = {"candidate_id": f"G{j:02d}-C{k:02d}", "years_exp": years,
                         "resume_text": f"Skills: {', '.join(shown)}. {extra}".strip()}
            rows.append({"job": job, "candidate": candidate, "label": label})
    return rows


if __name__ == "__main__":
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text("".join(json.dumps(r) + "\n" for r in build()), encoding="utf-8", newline="\n")
    print(f"Wrote {len(build())} pairs to {OUT.name}")
