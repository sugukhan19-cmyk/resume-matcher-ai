"""FastAPI service around the hybrid matcher."""
import json
import time
import uuid
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Annotated

from fastapi import FastAPI, Request
from pydantic import BaseModel, ConfigDict, Field, StringConstraints, field_validator
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from matcher.ranking.hybrid_matcher import load_config, score_candidate
from matcher.taxonomy.normalizer import extract_skills

MODEL_VERSION = "hybrid-v1.0"
MAX_RESUME_BYTES = 50_000
CORPUS = Path(__file__).resolve().parents[3] / "eval" / "golden_v1.jsonl"

Skill = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)]


class MatchRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    candidate_resume: str = Field(min_length=1)
    candidate_years_exp: float = Field(ge=0, le=60)
    job_title: str = Field(min_length=1, max_length=200)
    required_skills: list[Skill] = Field(min_length=1, max_length=100)
    preferred_skills: list[Skill] = Field(default_factory=list, max_length=100)
    min_years_exp: float = Field(default=1, ge=0, le=60)

    @field_validator("candidate_resume")
    @classmethod
    def limit_size(cls, value):
        if len(value.encode("utf-8")) > MAX_RESUME_BYTES:
            raise ValueError("resume is larger than 50KB")
        return value


class MatchResponse(BaseModel):
    model_config = ConfigDict(protected_namespaces=())

    score: float
    matched_required: list[str]
    missing_required: list[str]
    model_version: str
    latency_ms: float
    request_id: str


@asynccontextmanager
async def lifespan(app: FastAPI):
    # loaded and fitted once; requests only transform
    rows = [json.loads(line) for line in CORPUS.read_text(encoding="utf-8").splitlines()]
    texts = [r["candidate"]["resume_text"] for r in rows] + [r["job"]["description"] for r in rows]
    app.state.vectorizer = TfidfVectorizer(sublinear_tf=True).fit(texts)
    app.state.config = load_config()
    extract_skills("warm up")
    yield


app = FastAPI(title="Resume Matcher API", version=MODEL_VERSION, lifespan=lifespan)


@app.get("/healthz")
def healthz():
    return {"status": "ok", "model_version": MODEL_VERSION}


@app.post("/api/v1/match", response_model=MatchResponse)
def match(body: MatchRequest, request: Request):
    start = time.perf_counter()
    job_text = " ".join([body.job_title, *body.required_skills, *body.preferred_skills])
    matrix = request.app.state.vectorizer.transform([job_text, body.candidate_resume])
    similarity = min(1.0, max(0.0, float(cosine_similarity(matrix[0], matrix[1])[0][0])))
    job = {"required_skills": body.required_skills, "preferred_skills": body.preferred_skills,
           "min_years": body.min_years_exp}
    candidate = {"candidate_id": "request", "resume_text": body.candidate_resume,
                 "years_exp": body.candidate_years_exp}
    result = score_candidate(job, candidate, similarity, request.app.state.config)
    return MatchResponse(
        score=result["score"],
        matched_required=result["matched_required"],
        missing_required=result["missing_required"],
        model_version=MODEL_VERSION,
        latency_ms=round((time.perf_counter() - start) * 1000, 2),
        request_id=f"req_{uuid.uuid4().hex[:6]}",
    )
