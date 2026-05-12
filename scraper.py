import time
import random
import re
import requests
import pandas as pd
from bs4 import BeautifulSoup
from pathlib import Path


DATA_DIR = Path("data")
DATA_DIR.mkdir(exist_ok=True)

RAW_CSV_PATH = DATA_DIR / "raw_jobs.csv"
RAW_JSON_PATH = DATA_DIR / "raw_jobs.json"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                  "AppleWebKit/537.36 (KHTML, like Gecko) "
                  "Chrome/124.0 Safari/537.36"
}


def clean_text(text):
    if text is None:
        return ""
    text = str(text)
    text = re.sub(r"<.*?>", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def safe_get_json(url, params=None, headers=None, timeout=30):
    response = requests.get(
        url,
        params=params,
        headers=headers or HEADERS,
        timeout=timeout
    )
    response.raise_for_status()
    return response.json()



def parse_remoteok_job(job):
    tags = job.get("tags") or []

    return {
        "id": f"remoteok_{job.get('id')}",
        "source": "RemoteOK",
        "title": job.get("position"),
        "company": job.get("company"),
        "area": job.get("location") or "Remote",
        "experience": "Not specified",
        "employment": "Full-time",
        "schedule": "Remote",
        "salary": job.get("salary_min") or job.get("salary_max"),
        "currency": "USD",
        "published_at": job.get("date"),
        "url": job.get("url"),
        "requirement": " ".join(tags),
        "responsibility": job.get("description") or "",
        "search_query": "remoteok",
        "remote": True,
    }


def fetch_remoteok():
    print("\nFetching RemoteOK jobs...")
    jobs = []

    try:
        data = safe_get_json("https://remoteok.com/api")
        for item in data:
            if isinstance(item, dict) and item.get("position"):
                jobs.append(parse_remoteok_job(item))
    except Exception as error:
        print(f"RemoteOK error: {error}")

    print(f"RemoteOK collected: {len(jobs)}")
    return jobs




def parse_arbeitnow_job(job):
    tags = job.get("tags") or []

    return {
        "id": f"arbeitnow_{job.get('slug')}",
        "source": "Arbeitnow",
        "title": job.get("title"),
        "company": job.get("company_name"),
        "area": job.get("location") or "Global",
        "experience": "Not specified",
        "employment": "Full-time",
        "schedule": "Remote" if job.get("remote") else "Office / Hybrid",
        "salary": None,
        "currency": None,
        "published_at": job.get("created_at"),
        "url": job.get("url"),
        "requirement": " ".join(tags),
        "responsibility": job.get("description") or "",
        "search_query": "arbeitnow",
        "remote": bool(job.get("remote")),
    }


def fetch_arbeitnow(max_pages=120):
    print("\nFetching Arbeitnow jobs...")
    jobs = []

    for page in range(1, max_pages + 1):
        try:
            data = safe_get_json(
                f"https://www.arbeitnow.com/api/job-board-api?page={page}"
            )
        except Exception as error:
            print(f"Arbeitnow stop page={page}: {error}")
            break

        page_jobs = data.get("data", [])
        if not page_jobs:
            break

        for item in page_jobs:
            jobs.append(parse_arbeitnow_job(item))

        print(f"Arbeitnow page {page}: total = {len(jobs)}")
        time.sleep(0.05)

    print(f"Arbeitnow collected: {len(jobs)}")
    return jobs




def parse_remotive_job(job):
    tags = job.get("tags") or []

    return {
        "id": f"remotive_{job.get('id')}",
        "source": "Remotive",
        "title": job.get("title"),
        "company": job.get("company_name"),
        "area": job.get("candidate_required_location") or "Remote",
        "experience": "Not specified",
        "employment": job.get("job_type") or "Full-time",
        "schedule": "Remote",
        "salary": None,
        "currency": None,
        "published_at": job.get("publication_date"),
        "url": job.get("url"),
        "requirement": " ".join(tags),
        "responsibility": job.get("description") or "",
        "search_query": "remotive",
        "remote": True,
    }


def fetch_remotive():
    print("\nFetching Remotive jobs...")
    jobs = []

    try:
        data = safe_get_json("https://remotive.com/api/remote-jobs")
        for item in data.get("jobs", []):
            jobs.append(parse_remotive_job(item))
    except Exception as error:
        print(f"Remotive error: {error}")

    print(f"Remotive collected: {len(jobs)}")
    return jobs



def parse_themuse_job(job, keyword):
    locations = job.get("locations") or []
    categories = job.get("categories") or []
    levels = job.get("levels") or []
    company = job.get("company") or {}

    area = ", ".join([x.get("name", "") for x in locations]) or "Global"
    category_text = " ".join([x.get("name", "") for x in categories])
    level_text = ", ".join([x.get("name", "") for x in levels]) or "Not specified"

    return {
        "id": f"themuse_{job.get('id')}",
        "source": "The Muse",
        "title": job.get("name"),
        "company": company.get("name"),
        "area": area,
        "experience": level_text,
        "employment": "Full-time",
        "schedule": "Remote" if "remote" in area.lower() else "Office / Hybrid",
        "salary": None,
        "currency": None,
        "published_at": job.get("publication_date"),
        "url": job.get("refs", {}).get("landing_page"),
        "requirement": category_text,
        "responsibility": job.get("contents") or "",
        "search_query": f"themuse_{keyword}",
        "remote": "remote" in area.lower(),
    }


def fetch_themuse(max_pages=80):
    print("\nFetching The Muse jobs...")
    jobs = []

    keywords = [
        None,
        "data scientist",
        "data analyst",
        "machine learning",
        "python",
        "software engineer",
        "backend",
        "frontend",
        "devops",
        "qa",
        "business analyst",
        "product analyst",
        "engineering",
        "analytics",
    ]

    for keyword in keywords:
        label = keyword if keyword else "all"
        print(f"\nThe Muse keyword: {label}")

        for page in range(1, max_pages + 1):
            params = {
                "page": page,
                "descending": "true"
            }

            if keyword:
                params["q"] = keyword

            try:
                data = safe_get_json(
                    "https://www.themuse.com/api/public/jobs",
                    params=params
                )
            except Exception as error:
                print(f"The Muse stop keyword={label}, page={page}: {error}")
                break

            page_jobs = data.get("results", [])
            if not page_jobs:
                break

            for item in page_jobs:
                jobs.append(parse_themuse_job(item, label))

            print(f"The Muse keyword={label}, page {page}: total = {len(jobs)}")
            time.sleep(0.05)

    print(f"The Muse collected: {len(jobs)}")
    return jobs



def parse_jobicy_job(job, tag):
    tags = job.get("jobTags") or []

    if isinstance(tags, str):
        tags = [tags]

    return {
        "id": f"jobicy_{job.get('id')}",
        "source": "Jobicy",
        "title": job.get("jobTitle"),
        "company": job.get("companyName"),
        "area": job.get("jobGeo") or "Remote",
        "experience": job.get("jobLevel") or "Not specified",
        "employment": job.get("jobType") or "Full-time",
        "schedule": "Remote",
        "salary": job.get("annualSalaryMin") or job.get("annualSalaryMax"),
        "currency": "USD",
        "published_at": job.get("pubDate"),
        "url": job.get("url"),
        "requirement": " ".join(tags),
        "responsibility": job.get("jobDescription") or job.get("jobExcerpt") or "",
        "search_query": f"jobicy_{tag}",
        "remote": True,
    }


def fetch_jobicy():
    print("\nFetching Jobicy jobs...")
    jobs = []

    tags = [
        "python",
        "developer",
        "software",
        "devops",
        "analyst",
        "product",
        "data-science",
    ]

    for tag in tags:
        try:
            data = safe_get_json(
                "https://jobicy.com/api/v2/remote-jobs",
                params={"count": 50, "tag": tag}
            )
        except Exception as error:
            print(f"Jobicy error tag={tag}: {error}")
            continue

        for item in data.get("jobs", []):
            jobs.append(parse_jobicy_job(item, tag))

        print(f"Jobicy tag={tag}: total = {len(jobs)}")
        time.sleep(0.05)

    print(f"Jobicy collected: {len(jobs)}")
    return jobs



def parse_hh_salary(text):
    text = clean_text(text)
    if not text:
        return None, None

    currency = "RUB" if "₽" in text or "руб" in text.lower() else None
    nums = re.findall(r"\d[\d\s]*", text)
    nums = [int(x.replace(" ", "")) for x in nums]

    if not nums:
        return None, currency

    if len(nums) >= 2:
        return int(sum(nums[:2]) / 2), currency

    return nums[0], currency


def parse_hh_card(card, query):
    title_tag = card.select_one('[data-qa="serp-item__title"]')
    company_tag = card.select_one('[data-qa="vacancy-serp__vacancy-employer-text"]')
    area_tag = card.select_one('[data-qa="vacancy-serp__vacancy-address"]')
    salary_tag = card.select_one('[data-qa="vacancy-serp__vacancy-compensation"]')

    title = clean_text(title_tag.get_text()) if title_tag else None
    url = title_tag.get("href") if title_tag else None
    company = clean_text(company_tag.get_text()) if company_tag else None
    area = clean_text(area_tag.get_text()) if area_tag else "Russia"
    salary_text = clean_text(salary_tag.get_text()) if salary_tag else ""

    salary, currency = parse_hh_salary(salary_text)

    if not title or not company:
        return None

    source_id = url.split("?")[0].rstrip("/").split("/")[-1] if url else f"{title}_{company}"

    return {
        "id": f"hh_{source_id}",
        "source": "HH.ru",
        "title": title,
        "company": company,
        "area": area,
        "experience": "Not specified",
        "employment": "Full-time",
        "schedule": "Remote" if "удален" in title.lower() or "remote" in title.lower() else "Office / Hybrid",
        "salary": salary,
        "currency": currency,
        "published_at": None,
        "url": url,
        "requirement": "",
        "responsibility": "",
        "search_query": f"hh_{query}",
        "remote": "удален" in title.lower() or "remote" in title.lower(),
    }


def fetch_hh_html(max_pages=25):
    print("\nFetching HH.ru HTML jobs...")
    jobs = []

    queries = [
        "Data Scientist",
        "Data Analyst",
        "Machine Learning",
        "ML Engineer",
        "Python Developer",
        "Backend Developer",
        "Frontend Developer",
        "DevOps",
        "QA Engineer",
        "Business Analyst",
        "Data Engineer",
        "BI Analyst",
        "Аналитик данных",
        "Разработчик Python",
    ]

    for query in queries:
        print(f"\nHH query: {query}")

        for page in range(max_pages):
            params = {
                "text": query,
                "area": 113,
                "page": page,
            }

            try:
                response = requests.get(
                    "https://hh.ru/search/vacancy",
                    params=params,
                    headers=HEADERS,
                    timeout=30
                )
                response.raise_for_status()
            except Exception as error:
                print(f"HH stop query={query}, page={page}: {error}")
                break

            soup = BeautifulSoup(response.text, "html.parser")
            cards = soup.select('[data-qa="vacancy-serp__vacancy"]')

            if not cards:
                cards = soup.select(".serp-item")

            if not cards:
                print(f"HH no cards query={query}, page={page}")
                break

            before = len(jobs)

            for card in cards:
                parsed = parse_hh_card(card, query)
                if parsed:
                    jobs.append(parsed)

            print(f"HH query={query}, page={page + 1}: total = {len(jobs)}")

            if len(jobs) == before:
                break

            time.sleep(random.uniform(0.3, 0.8))

    print(f"HH HTML collected: {len(jobs)}")
    return jobs




def parse_habr_card(card, query):
    title_tag = card.select_one(".vacancy-card__title a")
    company_tag = card.select_one(".vacancy-card__company-title")
    meta_text = clean_text(card.get_text(" "))

    title = clean_text(title_tag.get_text()) if title_tag else None
    company = clean_text(company_tag.get_text()) if company_tag else "Unknown"
    url = None

    if title_tag and title_tag.get("href"):
        url = "https://career.habr.com" + title_tag.get("href")

    if not title:
        return None

    source_id = url.rstrip("/").split("/")[-1] if url else f"{title}_{company}"

    remote = "удален" in meta_text.lower() or "remote" in meta_text.lower()

    return {
        "id": f"habr_{source_id}",
        "source": "Habr Career",
        "title": title,
        "company": company,
        "area": "Russia / Global",
        "experience": "Not specified",
        "employment": "Full-time",
        "schedule": "Remote" if remote else "Office / Hybrid",
        "salary": None,
        "currency": None,
        "published_at": None,
        "url": url,
        "requirement": meta_text,
        "responsibility": "",
        "search_query": f"habr_{query}",
        "remote": remote,
    }


def fetch_habr(max_pages=50):
    print("\nFetching Habr Career jobs...")
    jobs = []

    queries = [
        "data scientist",
        "data analyst",
        "machine learning",
        "python",
        "backend",
        "frontend",
        "devops",
        "qa",
        "analyst",
        "data engineer",
    ]

    for query in queries:
        print(f"\nHabr query: {query}")

        for page in range(1, max_pages + 1):
            params = {
                "q": query,
                "page": page,
                "type": "all"
            }

            try:
                response = requests.get(
                    "https://career.habr.com/vacancies",
                    params=params,
                    headers=HEADERS,
                    timeout=30
                )
                response.raise_for_status()
            except Exception as error:
                print(f"Habr stop query={query}, page={page}: {error}")
                break

            soup = BeautifulSoup(response.text, "html.parser")
            cards = soup.select(".vacancy-card")

            if not cards:
                print(f"Habr no cards query={query}, page={page}")
                break

            before = len(jobs)

            for card in cards:
                parsed = parse_habr_card(card, query)
                if parsed:
                    jobs.append(parsed)

            print(f"Habr query={query}, page={page}: total = {len(jobs)}")

            if len(jobs) == before:
                break

            time.sleep(random.uniform(0.3, 0.8))

    print(f"Habr collected: {len(jobs)}")
    return jobs


# =========================
# Main
# =========================

def main():
    all_jobs = []

    all_jobs.extend(fetch_remoteok())
    all_jobs.extend(fetch_arbeitnow())
    all_jobs.extend(fetch_remotive())
    all_jobs.extend(fetch_themuse())
    all_jobs.extend(fetch_jobicy())

    # Friend-style HTML scraping
    all_jobs.extend(fetch_hh_html())
    all_jobs.extend(fetch_habr())

    df = pd.DataFrame(all_jobs)

    if not df.empty:
        before = len(df)
        df = df.drop_duplicates(subset=["id"])
        df = df.dropna(subset=["title", "company", "area"])
        after = len(df)

        print(f"\nDuplicates removed: {before - after}")
        print(f"Unique rows after scraper: {after}")

    df.to_csv(RAW_CSV_PATH, index=False)
    df.to_json(RAW_JSON_PATH, orient="records", force_ascii=False, indent=2)

    print("\nDone.")
    print(f"Saved CSV: {RAW_CSV_PATH}")
    print(f"Saved JSON: {RAW_JSON_PATH}")
    print(f"Total unique rows: {len(df)}")


if __name__ == "__main__":
    main()