import pytest

from matcher.taxonomy.normalizer import extract_skills


@pytest.mark.parametrize(
    "text, expected",
    [
        ("NodeJS, Vue 3, C++, sklearn", ["cpp", "nodejs", "scikit-learn", "vue"]),
        ("Node.js, Vue.js, C++, scikit-learn", ["cpp", "nodejs", "scikit-learn", "vue"]),
        ("C# and .NET developer", ["csharp", "dotnet"]),
        ("I know Python.", ["python"]),
        ("PYTHON, python3, py", ["python"]),
        ("Golang and Go services", ["go"]),
        ("Statistics in R, SQL", ["r", "sql"]),
        ("React Native apps", ["react-native"]),
        ("Used GitHub Actions", ["github-actions"]),
        ("node\n   js backend", ["nodejs"]),
    ],
)
def test_extracts_skills(text, expected):
    assert extract_skills(text)["canonical_skills"] == expected


@pytest.mark.parametrize(
    "text, forbidden",
    [
        ("Google Sheets & good leadership", "go"),
        ("React developer", "r"),
        ("Worked in R&D", "r"),
        ("JavaScript only", "java"),
        ("Digital marketing", "git"),
        ("HTML basics", "machine-learning"),
    ],
)
def test_false_positive_traps(text, forbidden):
    assert forbidden not in extract_skills(text)["canonical_skills"]


@pytest.mark.parametrize("text", ["", "   ", None])
def test_empty_text(text):
    assert extract_skills(text) == {"canonical_skills": [], "matched_aliases": []}


def test_duplicates_are_removed():
    result = extract_skills("Docker, docker, Docker")
    assert result["canonical_skills"] == ["docker"]
    assert result["matched_aliases"] == ["Docker", "docker"]
