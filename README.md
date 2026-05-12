# IT & Data Science Job Market Dashboard

This project analyzes IT and Data Science job postings collected from Russian and global public job sources.

The goal is to scrape job postings, clean and preprocess the dataset, and build an interactive dashboard for job market analysis.

## Dataset

The final cleaned dataset contains 6,882 job postings after preprocessing and deduplication.

Data sources:

- HH.ru HTML pages
- Habr Career HTML pages
- RemoteOK API
- Arbeitnow API
- Remotive API
- The Muse API
- Jobicy API

The dataset combines Russian and global job postings. Different sources provide different field coverage, so all postings are normalized into one common schema.

## Pipeline

1. scraper.py collects raw job postings from public APIs and HTML pages.
2. clean_data.py cleans and preprocesses the dataset.
3. app.py builds an interactive Streamlit dashboard.

## Preprocessing

The cleaning step includes:

- removing duplicate postings by unique job ID
- removing incomplete rows
- cleaning HTML tags from descriptions
- combining text fields for analysis
- extracting technical skills
- classifying postings into IT/Data categories
- normalizing remote/office format
- normalizing experience level
- saving the final cleaned dataset

## Dashboard Features

The dashboard includes:

- total number of cleaned job postings
- number of unique companies
- Russian vs global source split
- job postings by category
- remote vs office/hybrid distribution
- experience level distribution
- top technical skills
- skills by category
- data source distribution
- top hiring companies
- searchable vacancy table

Salary analysis is not used as the main dashboard focus because salary information is available only for a small subset of public job postings.

## Project Structure

bonus/
- app.py
- scraper.py
- clean_data.py
- requirements.txt
- README.md
- data/
  - raw_jobs.csv
  - raw_jobs.json
  - clean_jobs.csv

## How to Run

Install dependencies:

pip install -r requirements.txt

Collect raw data:

python scraper.py

Clean data:

python clean_data.py

Run dashboard:

python -m streamlit run app.py

## Technologies

- Python
- Pandas
- Requests
- BeautifulSoup
- Streamlit
- Plotly

## Result

The final result is an interactive dashboard that visualizes the structure of IT and Data Science job postings across Russian and global sources.
