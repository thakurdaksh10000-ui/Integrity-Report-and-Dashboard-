import re
from pathlib import Path

import pandas as pd
import streamlit as st


# Project paths
PROJECT_FOLDER = Path(__file__).resolve().parent
LOG_FILE = PROJECT_FOLDER / "filewatch.log"


# Read and parse the log file
def read_log_file():
    events = []

    if not LOG_FILE.exists():
        return pd.DataFrame(
            columns=["Timestamp", "Type", "File"]
        )

    # Supports standard Python logging timestamps
    pattern = re.compile(
        r"(?P<timestamp>\d{4}-\d{2}-\d{2} "
        r"\d{2}:\d{2}:\d{2}(?:,\d+)?)"
        r".*?\b(?P<type>ADDED|MODIFIED|DELETED)\s*:"
        r"\s*(?P<file>.+)$",
        re.IGNORECASE
    )

    try:
        with open(LOG_FILE, "r", encoding="utf-8") as log:
            for line in log:
                match = pattern.search(line)

                if match:
                    timestamp_text = match.group("timestamp")
                    timestamp_text = timestamp_text.replace(",", ".")

                    try:
                        timestamp = pd.to_datetime(timestamp_text)
                    except ValueError:
                        continue

                    events.append({
                        "Timestamp": timestamp,
                        "Type": match.group("type").upper(),
                        "File": match.group("file").strip()
                    })

    except OSError as error:
        st.error(f"Could not read log file: {error}")

    return pd.DataFrame(
        events,
        columns=["Timestamp", "Type", "File"]
    )


# Generate a Markdown report
def generate_report(data):
    report = [
        "# FileWatch - File Integrity Report",
        "",
        f"Total recorded changes: {len(data)}",
        "",
        "## Change Summary",
        ""
    ]

    if data.empty:
        report.append("No file changes have been recorded.")
    else:
        counts = data["Type"].value_counts()

        for change_type in ["ADDED", "MODIFIED", "DELETED"]:
            report.append(
                f"- {change_type}: {counts.get(change_type, 0)}"
            )

        report.extend(["", "## Change History", ""])

        for _, event in data.iterrows():
            report.append(
                f"- {event['Timestamp']} | "
                f"{event['Type']} | {event['File']}"
            )

    return "\n".join(report)


# Streamlit page
st.set_page_config(
    page_title="FileWatch Dashboard",
    page_icon="🔐",
    layout="wide"
)

st.title("🔐 FileWatch Dashboard")
st.write("File Integrity Monitoring and Change History")

# Read events
df = read_log_file()

if df.empty:
    st.info(
        "No change events found. Run your FileWatch monitor "
        "and make a test file change first."
    )
else:
    # Latest changes first
    df = df.sort_values("Timestamp", ascending=False)

    # Summary counts
    added = int((df["Type"] == "ADDED").sum())
    modified = int((df["Type"] == "MODIFIED").sum())
    deleted = int((df["Type"] == "DELETED").sum())

    st.subheader("Change Summary")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Changes", len(df))
    col2.metric("Added", added)
    col3.metric("Modified", modified)
    col4.metric("Deleted", deleted)

    # Recent event table
    st.subheader("Recent File Changes")
    st.dataframe(
        df.head(20),
        use_container_width=True,
        hide_index=True
    )

    # Change counts chart
    st.subheader("Changes by Type")

    counts = (
        df["Type"]
        .value_counts()
        .reindex(["ADDED", "MODIFIED", "DELETED"], fill_value=0)
    )

    st.bar_chart(counts)

    # Timeline chart
    st.subheader("Change Timeline")

    timeline = df.copy()
    timeline["Hour"] = timeline["Timestamp"].dt.floor("h")

    timeline_counts = (
        timeline.groupby("Hour")
        .size()
        .reset_index(name="Changes")
        .set_index("Hour")
    )

    st.line_chart(timeline_counts)

    # Report download
    st.subheader("Download Integrity Report")

    report_text = generate_report(df)

    st.download_button(
        label="Download Markdown Report",
        data=report_text,
        file_name="filewatch_report.md",
        mime="text/markdown"
    )

st.caption("FileWatch - Educational file integrity monitoring project.")



