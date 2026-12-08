
import streamlit as st
import pandas as pd
import plotly.express as px

# ==================================================
# 1. PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="Netflix Analytics Dashboard",
    page_icon="🎬",
    layout="wide"
)

# ==================================================
# 2. CUSTOM DESIGN
# ==================================================

st.markdown("""
<style>
.stApp {
    background-color: #101010;
    color: white;
}

h1, h2, h3 {
    color: #E50914 !important;
}

[data-testid="stMetric"] {
    background-color: #202020;
    padding: 20px;
    border-radius: 12px;
    border-left: 4px solid #E50914;
}

/* KPI LABELS */
[data-testid="stMetricLabel"] {
    color: #FFFFFF !important;
    font-size: 16px !important;
    font-weight: bold !important;
}

/* KPI VALUES */
[data-testid="stMetricValue"] {
    color: #FFFFFF !important;
    font-size: 36px !important;
    font-weight: bold !important;
}

/* KPI DELTA */
[data-testid="stMetricDelta"] {
    color: #00FF99 !important;
}

.stButton button {
    background-color: #E50914;
    color: white;
    border-radius: 8px;
}
</style>
""", unsafe_allow_html=True)


# ==================================================
# 3. LOAD DATA FUNCTION
# ==================================================

@st.cache_data
def load_data():

    df = pd.read_csv(
        "netflix_titles.csv",
        encoding="utf-8-sig"
    )

    # Clean column names
    df.columns = (
        df.columns.astype(str)
        .str.strip()
        .str.lower()
        .str.replace(" ", "_", regex=False)
        .str.replace("\ufeff", "", regex=False)
    )

    # Handle alternative column names
    aliases = {
        "genre": "listed_in",
        "genres": "listed_in",
        "releaseyear": "release_year",
        "year": "release_year",
        "content_type": "type"
    }

    df = df.rename(columns=aliases)

    # Required columns
    required_columns = [
        "type",
        "country",
        "listed_in",
        "rating",
        "title",
        "release_year",
        "duration"
    ]

    # Add missing columns safely
    for col in required_columns:
        if col not in df.columns:
            df[col] = pd.NA

    # Clean text columns
    text_columns = [
        "type",
        "country",
        "listed_in",
        "rating",
        "title",
        "duration"
    ]

    for col in text_columns:
        df[col] = (
            df[col]
            .fillna("Unknown")
            .astype(str)
            .str.strip()
        )

    # Convert release year into numeric
    df["release_year"] = pd.to_numeric(
        df["release_year"],
        errors="coerce"
    )

    return df


# ==================================================
# 4. CHART STYLE FUNCTION
# ==================================================

def style_chart(fig):

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="#101010",
        plot_bgcolor="#202020",

        font=dict(
            family="Arial",
            color="white",
            size=14
        ),

        title_font=dict(
            color="#E50914",
            size=22
        ),

        legend=dict(
            font=dict(color="white", size=13)
        ),

        margin=dict(
            l=80,
            r=40,
            t=80,
            b=60
        )
    )

    fig.update_xaxes(
        tickfont=dict(color="white", size=13),
        title_font=dict(color="white", size=16),
        showgrid=True,
        gridcolor="#444444",
        linecolor="white"
    )

    fig.update_yaxes(
        tickfont=dict(color="white", size=13),
        title_font=dict(color="white", size=16),
        showgrid=True,
        gridcolor="#444444",
        linecolor="white"
    )

    return fig


# ==================================================
# 5. MAIN DASHBOARD FUNCTION
# ==================================================

def main():

    df = load_data()

    # HEADER

    st.markdown(
        "<h1 style='text-align:center;'>"
        "🎬 NETFLIX ANALYTICS"
        "</h1>",
        unsafe_allow_html=True
    )

    st.markdown(
        "<p style='text-align:center;'>"
        "Explore Movies and TV Shows Worldwide"
        "</p>",
        unsafe_allow_html=True
    )

    st.divider()

    # ==================================================
    # 6. SIDEBAR FILTERS
    # ==================================================

    st.sidebar.title("🎯 Dashboard Filters")

    content_types = sorted(
        df["type"].unique().tolist()
    )

    selected_types = st.sidebar.multiselect(
        "Select Content Type",
        content_types,
        default=content_types
    )

    search_text = st.sidebar.text_input(
        "🔍 Search Movie or TV Show"
    )

    countries = sorted({
        country.strip()
        for items in df["country"]
        for country in str(items).split(",")
        if country.strip()
        and country.strip().lower() != "unknown"
    })

    selected_country = st.sidebar.selectbox(
        "🌍 Select Country",
        ["All Countries"] + countries
    )

    all_genres = sorted({
        genre.strip()
        for items in df["listed_in"]
        for genre in str(items).split(",")
        if genre.strip()
        and genre.strip().lower() != "unknown"
    })

    selected_genres = st.sidebar.multiselect(
        "🎭 Select Genre",
        all_genres,
        placeholder="Choose genres"
    )

    years = df["release_year"].dropna()

    if not years.empty:

        min_year = int(years.min())
        max_year = int(years.max())

        if min_year == max_year:

            selected_years = (min_year, max_year)

            st.sidebar.write(
                "📅 Release Year:", min_year
            )

        else:

            selected_years = st.sidebar.slider(
                "📅 Release Year",
                min_value=min_year,
                max_value=max_year,
                value=(min_year, max_year)
            )

    else:
        selected_years = None

    # ==================================================
    # 7. APPLY FILTERS (CORRECTED)
    # ==================================================

    filtered_df = df[
        df["type"].isin(selected_types)
    ].copy()

    # SEARCH FILTER

    if search_text:

        filtered_df = filtered_df[
            filtered_df["title"].str.contains(
                search_text.strip(),
                case=False,
                na=False,
                regex=False
            )
        ]

    # COUNTRY FILTER

    if selected_country != "All Countries":

        filtered_df = filtered_df[
            filtered_df["country"].apply(
                lambda value: selected_country.lower()
                in [
                    item.strip().lower()
                    for item in str(value).split(",")
                ]
            )
        ]

    # GENRE FILTER

    if selected_genres:

        filtered_df = filtered_df[
            filtered_df["listed_in"].apply(
                lambda value: any(
                    genre.lower() in [
                        item.strip().lower()
                        for item in str(value).split(",")
                    ]
                    for genre in selected_genres
                )
            )
        ]

    # RELEASE YEAR FILTER

    if selected_years is not None:

        filtered_df = filtered_df[
            filtered_df["release_year"].between(
                selected_years[0],
                selected_years[1]
            )
        ]

    # ==================================================
    # 8. KPI STATISTICS
    # ==================================================

    st.subheader("📊 Netflix Overview")

    total = len(filtered_df)

    movies = (
        filtered_df["type"].str.lower() == "movie"
    ).sum()

    shows = (
        filtered_df["type"].str.lower() == "tv show"
    ).sum()

    movie_percentage = (
        movies / total * 100 if total > 0 else 0
    )

    show_percentage = (
        shows / total * 100 if total > 0 else 0
    )

    avg_year = filtered_df["release_year"].mean()

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Total Titles",
        f"{total:,}"
    )

    col2.metric(
        "Total Movies",
        f"{movies:,}",
        f"{movie_percentage:.1f}% of titles"
    )

    col3.metric(
        "Total TV Shows",
        f"{shows:,}",
        f"{show_percentage:.1f}% of titles"
    )

    col4.metric(
        "Average Release Year",
        f"{avg_year:.0f}"
        if pd.notna(avg_year) else "N/A"
    )

    st.divider()

    # Check empty results

    if filtered_df.empty:

        st.warning(
            "No Netflix titles found. Please change your filters."
        )

        return

    # ==================================================
    # 9. MOVIES VS TV SHOWS
    # ==================================================

    st.subheader("🎞️ Movies vs TV Shows")

    type_count = (
        filtered_df["type"]
        .value_counts()
        .rename_axis("Type")
        .reset_index(name="Count")
    )

    fig1 = px.pie(
        type_count,
        names="Type",
        values="Count",
        hole=0.5,
        color_discrete_sequence=[
            "#E50914", "#564D4D"
        ],
        title="Content Distribution"
    )

    st.plotly_chart(
        style_chart(fig1),
        use_container_width=True
    )

    # ==================================================
    # 10. COUNTRY ANALYSIS
    # ==================================================

    st.subheader("🌍 Top 10 Countries")

    country_data = (
        filtered_df[
            filtered_df["country"] != "Unknown"
        ]["country"]
        .str.split(",")
        .explode()
        .str.strip()
        .value_counts()
        .head(10)
        .reset_index()
    )

    country_data.columns = ["Country", "Titles"]

    if not country_data.empty:

        fig2 = px.bar(
            country_data,
            x="Titles",
            y="Country",
            orientation="h",
            color="Titles",
            title="Top 10 Countries by Netflix Titles",
            color_continuous_scale=[
                "#5B0000", "#E50914"
            ]
        )

        fig2.update_layout(
            yaxis={
                "categoryorder": "total ascending"
            }
        )

        st.plotly_chart(
            style_chart(fig2),
            use_container_width=True
        )

    else:

        st.info("No country data available.")

    # ==================================================
    # 11. RELEASE YEAR ANALYSIS
    # ==================================================

    st.subheader("📅 Release Year Analysis")

    year_data = (
        filtered_df["release_year"]
        .dropna()
        .value_counts()
        .sort_index()
        .reset_index()
    )

    year_data.columns = ["Year", "Titles"]

    if not year_data.empty:

        fig3 = px.line(
            year_data,
            x="Year",
            y="Titles",
            markers=True,
            title="Netflix Titles by Release Year",
            color_discrete_sequence=["#E50914"]
        )

        st.plotly_chart(
            style_chart(fig3),
            use_container_width=True
        )

    else:

        st.info("No release year data available.")

    # ==================================================
    # 12. GENRE ANALYSIS
    # ==================================================

    st.subheader("🎭 Popular Genres")

    genre_data = (
        filtered_df[
            filtered_df["listed_in"] != "Unknown"
        ]["listed_in"]
        .str.split(",")
        .explode()
        .str.strip()
        .value_counts()
        .head(10)
        .reset_index()
    )

    genre_data.columns = ["Genre", "Titles"]

    if not genre_data.empty:

        fig4 = px.bar(
            genre_data,
            x="Titles",
            y="Genre",
            orientation="h",
            color="Titles",
            title="Top 10 Netflix Genres",
            color_continuous_scale=[
                "#5B0000", "#E50914"
            ]
        )

        fig4.update_layout(
            yaxis={
                "categoryorder": "total ascending"
            }
        )

        st.plotly_chart(
            style_chart(fig4),
            use_container_width=True
        )

    else:

        st.info("No genre data available.")

    # ==================================================
    # 13. CONTENT RATINGS
    # ==================================================

    st.subheader("🔞 Content Ratings")

    rating_data = (
        filtered_df[
            filtered_df["rating"] != "Unknown"
        ]["rating"]
        .value_counts()
        .reset_index()
    )

    rating_data.columns = ["Rating", "Count"]

    if not rating_data.empty:

        fig5 = px.bar(
            rating_data,
            x="Rating",
            y="Count",
            color="Count",
            title="Netflix Content Ratings",
            color_continuous_scale=[
                "#5B0000", "#E50914"
            ]
        )

        st.plotly_chart(
            style_chart(fig5),
            use_container_width=True
        )

    else:

        st.info("No rating data available.")

    # ==================================================
    # 14. MOVIE DURATION
    # ==================================================

    st.subheader("⏱️ Movie Duration Analysis")

    movie_data = filtered_df[
        filtered_df["type"].str.lower() == "movie"
    ].copy()

    movie_data["Duration"] = pd.to_numeric(
        movie_data["duration"].str.extract(
            r"(\d+)"
        )[0],
        errors="coerce"
    )

    movie_data = movie_data.dropna(
        subset=["Duration"]
    )

    if not movie_data.empty:

        fig6 = px.histogram(
            movie_data,
            x="Duration",
            nbins=25,
            title="Distribution of Movie Duration",
            color_discrete_sequence=["#E50914"]
        )

        fig6.update_layout(
            xaxis_title="Duration (Minutes)",
            yaxis_title="Number of Movies"
        )

        st.plotly_chart(
            style_chart(fig6),
            use_container_width=True
        )

    else:

        st.info("No movie duration data available.")

    # ==================================================
    # 15. DATA TABLE
    # ==================================================

    st.subheader("📋 Netflix Dataset")

    st.write(
        f"Showing {len(filtered_df):,} records"
    )

    st.dataframe(
        filtered_df,
        use_container_width=True,
        hide_index=True
    )

    # ==================================================
    # 16. DOWNLOAD DATASET
    # ==================================================

    st.subheader("⬇️ Download Dataset")

    csv_data = filtered_df.to_csv(
        index=False
    ).encode("utf-8")

    st.download_button(
        label="Download Filtered Dataset",
        data=csv_data,
        file_name="netflix_filtered_data.csv",
        mime="text/csv"
    )

    # ==================================================
    # 17. FOOTER
    # ==================================================

    st.success(
        "Netflix Analytics Dashboard Loaded Successfully!"
    )

    st.markdown("""
    <p style='text-align:center;color:gray;'>
    Netflix Data Analysis Project |
    Python | Pandas | Plotly | Streamlit
    </p>
    """, unsafe_allow_html=True)


# ==================================================
# 18. RUN APPLICATION
# ==================================================

try:

    main()

except FileNotFoundError:

    st.error(
        "Dataset not found! Keep netflix_titles.csv "
        "in the same folder as app.py."
    )

except Exception as e:

    st.error(
        f"Application Error: {e}"
    )
