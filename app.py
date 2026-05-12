import pandas as pd
import streamlit as st
import plotly.express as px
from pathlib import Path
from collections import Counter


DATA_PATH = Path("data/clean_jobs.csv")

st.set_page_config(
    page_title="IT & Data Science Job Market",
    page_icon="📊",
    layout="wide"
)


CUSTOM_CSS = """
<style>
    header[data-testid="stHeader"] {
        display: none;
    }

    [data-testid="stToolbar"] {
        display: none;
    }

    #MainMenu {
        visibility: hidden;
    }

    footer {
        visibility: hidden;
    }

    [data-testid="stDecoration"] {
        display: none;
    }

    .stApp {
        background: linear-gradient(135deg, #0f172a 0%, #111827 45%, #020617 100%);
        color: #e5e7eb;
    }

    .main-title {
        font-size: 42px;
        font-weight: 800;
        letter-spacing: -0.04em;
        margin-bottom: 4px;
        color: #f8fafc;
    }

    .subtitle {
        color: #94a3b8;
        font-size: 15px;
        margin-bottom: 6px;
    }

    .hero-card {
        padding: 26px 28px;
        border-radius: 24px;
        background: linear-gradient(135deg, rgba(20, 184, 166, 0.16), rgba(59, 130, 246, 0.10));
        border: 1px solid rgba(148, 163, 184, 0.18);
        box-shadow: 0 20px 60px rgba(0, 0, 0, 0.28);
        margin-bottom: 24px;
    }

    .metric-card {
        padding: 22px 22px;
        border-radius: 20px;
        background: rgba(15, 23, 42, 0.78);
        border: 1px solid rgba(148, 163, 184, 0.18);
        box-shadow: 0 12px 34px rgba(0, 0, 0, 0.22);
        min-height: 126px;
    }

    .metric-label {
        color: #94a3b8;
        font-size: 13px;
        font-weight: 600;
        margin-bottom: 12px;
    }

    .metric-value {
        color: #f8fafc;
        font-size: 32px;
        font-weight: 800;
        letter-spacing: -0.03em;
    }

    .metric-note {
        color: #64748b;
        font-size: 12px;
        margin-top: 8px;
    }

    .section-card {
        padding: 20px;
        border-radius: 22px;
        background: rgba(15, 23, 42, 0.70);
        border: 1px solid rgba(148, 163, 184, 0.16);
        box-shadow: 0 12px 38px rgba(0, 0, 0, 0.20);
        margin-bottom: 16px;
        color: #cbd5e1;
    }

    .stTabs [data-baseweb="tab-list"] {
        gap: 10px;
    }

    .stTabs [data-baseweb="tab"] {
        background: rgba(15, 23, 42, 0.72);
        border-radius: 14px;
        padding: 10px 18px;
        border: 1px solid rgba(148, 163, 184, 0.16);
    }

    .stTabs [aria-selected="true"] {
        background: rgba(20, 184, 166, 0.20);
        color: #5eead4;
    }

    h2, h3 {
        color: #f8fafc;
    }
</style>
"""


@st.cache_data
def load_data():
    if not DATA_PATH.exists():
        st.error("clean_jobs.csv not found. Run scraper.py and clean_data.py first.")
        st.stop()

    df = pd.read_csv(DATA_PATH)

    if "remote" in df.columns:
        df["remote"] = df["remote"].astype(bool)

    if "source" not in df.columns:
        df["source"] = "Unknown"

    return df


def format_number(value):
    return f"{int(value):,}".replace(",", " ")


def make_metric_card(label, value, note=""):
    st.markdown(
        f"""
        <div class="metric-card">
            <div class="metric-label">{label}</div>
            <div class="metric-value">{value}</div>
            <div class="metric-note">{note}</div>
        </div>
        """,
        unsafe_allow_html=True
    )


def make_skill_df(df, n=25):
    skills = []

    for row in df["skills"].dropna():
        for skill in str(row).split(","):
            skill = skill.strip().lower()
            if skill and len(skill) > 1:
                skills.append(skill)

    counter = Counter(skills)

    return pd.DataFrame(
        counter.most_common(n),
        columns=["skill", "count"]
    )


def plot_layout(fig, height=430):
    fig.update_layout(
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font_color="#e5e7eb",
        title_font_size=18,
        margin=dict(l=20, r=20, t=60, b=20),
    )
    fig.update_xaxes(gridcolor="rgba(148, 163, 184, 0.18)")
    fig.update_yaxes(gridcolor="rgba(148, 163, 184, 0.10)")
    return fig


df = load_data()
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

total_postings = len(df)
unique_companies = df["company"].nunique()
unique_locations = df["area"].nunique()
source_count = df["source"].nunique()
remote_percent = int(df["remote"].mean() * 100) if len(df) else 0

top_category = df["category"].mode()[0] if len(df) else "N/A"
top_skill_df = make_skill_df(df, 1)
top_skill = top_skill_df.iloc[0]["skill"].title() if not top_skill_df.empty else "N/A"

russian_sources = ["HH.ru", "Habr Career"]
df["market_group"] = df["source"].apply(
    lambda x: "Russian sources" if x in russian_sources else "Global sources"
)

st.markdown(
    f"""
    <div class="hero-card">
        <div class="main-title">IT & Data Science Job Market Dashboard</div>
        <div class="subtitle">
            {format_number(total_postings)} cleaned job postings collected from Russian and global public sources.
        </div>
        <div class="subtitle">
            Pipeline: scraping → cleaning → deduplication → feature extraction → visualization.
        </div>
    </div>
    """,
    unsafe_allow_html=True
)


m1, m2, m3, m4 = st.columns(4)

with m1:
    make_metric_card("Cleaned Job Postings", format_number(total_postings), "after preprocessing and deduplication")

with m2:
    make_metric_card("Unique Companies", format_number(unique_companies), "distinct employers")

with m3:
    make_metric_card("Data Sources", format_number(source_count), "Russian and global sources")

with m4:
    make_metric_card("Remote Share", f"{remote_percent}%", "based on source signals and text")


m5, m6, m7, m8 = st.columns(4)

with m5:
    make_metric_card("Unique Locations", format_number(unique_locations), "cities, countries, remote labels")

with m6:
    make_metric_card("Top Category", top_category, "largest job group")

with m7:
    make_metric_card("Top Skill", top_skill, "most frequent extracted skill")

with m8:
    make_metric_card("Categories", format_number(df["category"].nunique()), "normalized job categories")


st.markdown("<br>", unsafe_allow_html=True)

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "Overview",
    "Skills",
    "Sources",
    "Companies",
    "Vacancies"
])


with tab1:
    c1, c2 = st.columns(2)

    with c1:
        category_counts = df["category"].value_counts().reset_index()
        category_counts.columns = ["category", "count"]

        fig = px.bar(
            category_counts,
            x="category",
            y="count",
            title="Job Postings by Category",
            text_auto=True
        )
        st.plotly_chart(plot_layout(fig), use_container_width=True)

    with c2:
        market_counts = df["market_group"].value_counts().reset_index()
        market_counts.columns = ["market_group", "count"]

        fig = px.pie(
            market_counts,
            names="market_group",
            values="count",
            title="Russian vs Global Sources",
            hole=0.55
        )
        fig.update_layout(
            height=430,
            paper_bgcolor="rgba(0,0,0,0)",
            font_color="#e5e7eb",
            title_font_size=18,
            margin=dict(l=20, r=20, t=60, b=20),
        )
        st.plotly_chart(fig, use_container_width=True)

    c3, c4 = st.columns(2)

    with c3:
        remote_counts = (
            df["remote"]
            .map({True: "Remote", False: "Office / Hybrid"})
            .value_counts()
            .reset_index()
        )
        remote_counts.columns = ["work_type", "count"]

        fig = px.pie(
            remote_counts,
            names="work_type",
            values="count",
            title="Remote vs Office / Hybrid",
            hole=0.55
        )
        fig.update_layout(
            height=430,
            paper_bgcolor="rgba(0,0,0,0)",
            font_color="#e5e7eb",
            title_font_size=18,
            margin=dict(l=20, r=20, t=60, b=20),
        )
        st.plotly_chart(fig, use_container_width=True)

    with c4:
        level_counts = df["level"].value_counts().reset_index()
        level_counts.columns = ["level", "count"]

        fig = px.bar(
            level_counts,
            x="level",
            y="count",
            title="Experience Level Distribution",
            text_auto=True
        )
        st.plotly_chart(plot_layout(fig), use_container_width=True)


with tab2:
    skills_df = make_skill_df(df, 25)

    c1, c2 = st.columns([2, 1])

    with c1:
        fig = px.bar(
            skills_df.sort_values("count"),
            x="count",
            y="skill",
            orientation="h",
            title="Top 25 Extracted Technical Skills",
            text_auto=True
        )
        st.plotly_chart(plot_layout(fig, height=720), use_container_width=True)

    with c2:
        st.markdown(
            """
            <div class="section-card">
                <b>Skills extraction</b><br><br>
                Skills were extracted from job titles, requirements, responsibilities,
                and tags. The goal is to identify the most frequent technical signals
                in IT and Data Science postings.
            </div>
            """,
            unsafe_allow_html=True
        )
        st.dataframe(skills_df, use_container_width=True, height=520)

    category_options = sorted(df["category"].dropna().unique().tolist())
    selected_category = st.selectbox("Select category for skills comparison", category_options)

    category_skill_df = make_skill_df(df[df["category"] == selected_category], 15)

    fig = px.bar(
        category_skill_df.sort_values("count"),
        x="count",
        y="skill",
        orientation="h",
        title=f"Top Skills in {selected_category}",
        text_auto=True
    )
    st.plotly_chart(plot_layout(fig, height=520), use_container_width=True)


with tab3:
    c1, c2 = st.columns(2)

    with c1:
        source_counts = df["source"].value_counts().reset_index()
        source_counts.columns = ["source", "count"]

        fig = px.bar(
            source_counts.sort_values("count"),
            x="count",
            y="source",
            orientation="h",
            title="Data Source Distribution",
            text_auto=True
        )
        st.plotly_chart(plot_layout(fig), use_container_width=True)

    with c2:
        source_category = (
            df.groupby(["source", "category"])
            .size()
            .reset_index(name="count")
        )

        fig = px.bar(
            source_category,
            x="source",
            y="count",
            color="category",
            title="Categories by Source"
        )
        st.plotly_chart(plot_layout(fig), use_container_width=True)

    st.markdown(
        """
        <div class="section-card">
            <b>Data source note</b><br><br>
            The dataset combines Russian job boards and global job APIs. Different sources provide different field coverage.
            Salary information is limited in public APIs, so the dashboard focuses on reliable fields:
            job title, company, source, location, category, skills, remote status, and experience level.
        </div>
        """,
        unsafe_allow_html=True
    )


with tab4:
    c1, c2 = st.columns(2)

    with c1:
        company_counts = df["company"].value_counts().head(20).reset_index()
        company_counts.columns = ["company", "count"]

        fig = px.bar(
            company_counts.sort_values("count"),
            x="count",
            y="company",
            orientation="h",
            title="Top 20 Hiring Companies",
            text_auto=True
        )
        st.plotly_chart(plot_layout(fig, height=620), use_container_width=True)

    with c2:
        category_company = (
            df.groupby(["category", "company"])
            .size()
            .reset_index(name="count")
            .sort_values("count", ascending=False)
            .head(25)
        )

        fig = px.scatter(
            category_company,
            x="category",
            y="company",
            size="count",
            title="Largest Company-Category Clusters",
            hover_data=["count"]
        )
        st.plotly_chart(plot_layout(fig, height=620), use_container_width=True)

    company_table = (
        df.groupby("company")
        .agg(
            postings=("id", "count"),
            categories=("category", "nunique"),
            sources=("source", "nunique"),
            remote_share=("remote", "mean")
        )
        .reset_index()
        .sort_values("postings", ascending=False)
    )

    company_table["remote_share"] = (company_table["remote_share"] * 100).round(1)

    st.dataframe(company_table.head(100), use_container_width=True, height=420)


with tab5:
    st.markdown(
        """
        <div class="section-card">
            <b>Final dataset</b><br><br>
            This table shows cleaned job postings after deduplication, text cleaning,
            skills extraction, category classification, and remote-status normalization.
        </div>
        """,
        unsafe_allow_html=True
    )

    show_columns = [
        "source",
        "title",
        "company",
        "area",
        "category",
        "level",
        "remote",
        "skills",
        "url"
    ]

    existing_columns = [col for col in show_columns if col in df.columns]

    st.dataframe(
        df[existing_columns].head(1000),
        use_container_width=True,
        height=680
    )