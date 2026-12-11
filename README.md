# data-analytics-workflows
Scripts and workflows for data analysis, visualization, and process automation.
# World Bank Open Data — Time-Series Coverage Auditor (CLI & Streamlit)

An interactive **Streamlit** web application and concurrent **Python CLI pipeline** that queries the **World Bank Open Data API (v2)** to audit country-level indicator completeness, identify missing annual observations, and distinguish periodic or archived series.

## Key Features
- **Interactive Streamlit Dashboard (`app.py`):** Select World Bank thematic topics (e.g., *Agriculture & Rural Development*, *Science & Technology*, *Climate Change*), filter by keywords, monitor live progress, and export audit results as CSV.
- **Concurrent API Engine (`wb_coverage_auditor.py`):** Uses `ThreadPoolExecutor` with exponential backoff retries (`urllib3.util.retry.Retry`) for reliable batch auditing.
- **Smart Gap Classification:** Separates `COMPLETE`, `PARTIAL_GAP`, `PERIODIC` (e.g., 5-year census/satellite series), `MISSING`, and `INVALID_CODE` indicators.

## Quick Start

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
