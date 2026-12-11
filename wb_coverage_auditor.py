import datetime
from concurrent.futures import ThreadPoolExecutor, as_completed
import pandas as pd
import streamlit as st
from wb_coverage_auditor import create_session, fetch_catalog, audit_indicator

st.set_page_config(
    page_title="World Bank Data Coverage Auditor",
    page_icon="🌍",
    layout="wide",
)

st.title("🌍 World Bank Open Data — Time-Series Coverage Auditor")
st.markdown(
    "Audit country-level indicator availability, detect missing annual gaps, "
    "and distinguish periodic series directly via the **World Bank API v2**."
)

# Sidebar Controls
with st.sidebar:
    st.header("Audit Parameters")
    country = st.text_input("ISO3 Country Code", value="TUR", max_chars=3).upper()

    topic_map = {
        "All Topics (Keyword Search)": None,
        "1 - Agriculture & Rural Development": "1",
        "4 - Education": "4",
        "8 - Environment": "8",
        "14 - Science & Technology": "14",
        "19 - Climate Change": "19",
    }
    selected_topic_label = st.selectbox("World Bank Topic", list(topic_map.keys()))
    topic_id = topic_map[selected_topic_label]

    search_query = st.text_input(
        "Keyword Filter (comma-separated)",
        placeholder="e.g., agriculture, irrigation, research",
    )
    limit = st.slider("Max Indicators to Audit", min_value=10, max_value=300, value=50, step=10)
    workers = st.slider("Concurrent API Workers", min_value=2, max_value=16, value=8)
    run_btn = st.button("Run Coverage Audit", type="primary", use_container_width=True)

if run_btn:
    session = create_session(insecure=False)
    current_year = datetime.date.today().year

    with st.spinner("Fetching World Bank indicator catalog..."):
        try:
            indicators = fetch_catalog(
                session=session,
                topic=topic_id,
                search=search_query if search_query.strip() else None,
                limit=limit,
            )
        except Exception as exc:
            st.error(f"Failed to fetch catalog: {exc}")
            st.stop()

    if not indicators:
        st.warning("No indicators matched your filter criteria.")
        st.stop()

    st.info(f"Auditing **{len(indicators)}** indicators for **{country}**...")
    progress_bar = st.progress(0)
    results = []

    with ThreadPoolExecutor(max_workers=workers) as executor:
        futures = {
            executor.submit(audit_indicator, session, ind, country, current_year): ind
            for ind in indicators
        }
        for idx, fut in enumerate(as_completed(futures), start=1):
            results.append(fut.result())
            progress_bar.progress(idx / len(indicators))

    df = pd.DataFrame(results)
    df["missing_years"] = df["missing_years"].apply(
        lambda yrs: ", ".join(str(y) for y in yrs) if isinstance(yrs, list) else ""
    )

    # Summary Metrics
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Audited", len(df))
    col2.metric("Complete", int((df["status"] == "COMPLETE").sum()))
    col3.metric("Partial Gaps", int((df["status"] == "PARTIAL_GAP").sum()))
    col4.metric("Missing / No Data", int((df["status"] == "MISSING").sum()))

    # Filter & Table View
    status_filter = st.multiselect(
        "Filter by Status",
        options=df["status"].unique().tolist(),
        default=df["status"].unique().tolist(),
    )
    filtered_df = df[df["status"].isin(status_filter)]
    st.dataframe(filtered_df, use_container_width=True, hide_index=True)

    # CSV Download
    csv_bytes = filtered_df.to_csv(index=False, encoding="utf-8-sig").encode("utf-8-sig")
    st.download_button(
        label="Download Audit Report (CSV)",
        data=csv_bytes,
        file_name=f"wb_coverage_{country}.csv",
        mime="text/csv",
    )
