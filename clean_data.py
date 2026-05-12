import re
import pandas as pd
from pathlib import Path


DATA_DIR = Path("data")
RAW_CSV_PATH = DATA_DIR / "raw_jobs.csv"
CLEAN_CSV_PATH = DATA_DIR / "clean_jobs.csv"


SKILLS = [
    "python", "sql", "excel", "pandas", "numpy", "scikit-learn", "sklearn",
    "machine learning", "ml", "deep learning", "pytorch", "tensorflow",
    "keras", "matplotlib", "seaborn", "plotly", "tableau", "power bi",
    "airflow", "spark", "hadoop", "docker", "kubernetes", "git",
    "linux", "postgresql", "mysql", "mongodb", "clickhouse",
    "java", "javascript", "typescript", "react", "vue", "node.js",
    "django", "fastapi", "flask", "etl", "a/b", "statistics",
    "nlp", "computer vision", "cv", "data analysis", "data science",
    "big data", "english", "aws", "azure", "gcp", "cloud",
    "ci/cd", "api", "rest", "graphql", "scala",
]


def clean_html(text):
    if pd.isna(text):
        return ""

    text = str(text)
    text = re.sub(r"<.*?>", " ", text)
    text = re.sub(r"&nbsp;|&amp;|&lt;|&gt;", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def extract_skills(text):
    text = str(text).lower()
    found = []

    for skill in SKILLS:
        if skill in text:
            found.append(skill)

    return ", ".join(sorted(set(found)))


def normalize_level(experience):
    if pd.isna(experience):
        return "Unknown"

    exp = str(experience).lower()

    if "senior" in exp or "lead" in exp or "более 6" in exp or "6" in exp:
        return "Senior"
    if "middle" in exp or "mid" in exp or "3" in exp:
        return "Middle"
    if "junior" in exp or "entry" in exp or "нет опыта" in exp or "no experience" in exp or "1" in exp:
        return "Junior"

    return "Not specified"


def detect_category(title):
    title = str(title).lower()

    if any(word in title for word in ["data scientist", "machine learning", "ml engineer", "ai engineer"]):
        return "Data Science"
    if any(word in title for word in ["data analyst", "business analyst", "product analyst", "bi analyst", "analyst", "аналитик"]):
        return "Analytics"
    if any(word in title for word in ["data engineer", "etl", "big data"]):
        return "Data Engineering"
    if any(word in title for word in ["devops", "sre", "site reliability"]):
        return "DevOps"
    if any(word in title for word in ["qa", "tester", "quality assurance", "тестировщик"]):
        return "QA"
    if any(word in title for word in ["python", "backend", "frontend", "developer", "software engineer", "разработчик", "engineer"]):
        return "Software Development"

    return "IT"


def main():
    if not RAW_CSV_PATH.exists():
        raise FileNotFoundError("raw_jobs.csv not found. Run scraper.py first.")

    df = pd.read_csv(RAW_CSV_PATH)

    df = df.drop_duplicates(subset=["id"])
    df = df.dropna(subset=["title", "company", "area"])

    df["requirement"] = df["requirement"].apply(clean_html)
    df["responsibility"] = df["responsibility"].apply(clean_html)

    df["full_text"] = (
        df["title"].fillna("") + " " +
        df["requirement"].fillna("") + " " +
        df["responsibility"].fillna("")
    )

    df["skills"] = df["full_text"].apply(extract_skills)
    df["level"] = df["experience"].apply(normalize_level)
    df["category"] = df["title"].apply(detect_category)

    df["salary"] = pd.to_numeric(df["salary"], errors="coerce")

    # Remove only clearly impossible salaries. Keep USD/global salaries.
    df.loc[df["salary"] < 100, "salary"] = None
    df.loc[df["salary"] > 1000000, "salary"] = None

    df["remote"] = df["remote"].astype(bool)

    df.to_csv(CLEAN_CSV_PATH, index=False)

    print("Cleaning completed.")
    print(f"Saved: {CLEAN_CSV_PATH}")
    print(f"Rows: {len(df)}")
    print(f"Rows with salary: {df['salary'].notna().sum()}")
    print(f"Unique companies: {df['company'].nunique()}")
    print(f"Unique locations: {df['area'].nunique()}")


if __name__ == "__main__":
    main()