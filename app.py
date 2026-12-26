
import sqlite3
import pandas as pd
import streamlit as st

DATABASE = "network_monitor.db"

# Page configuration
st.set_page_config(
    page_title="Network Monitor",
    page_icon="🌐",
    layout="wide"
)

# Dashboard heading
st.title("🌐 Network Monitoring Dashboard")
st.caption("Monitor your network performance and reliability.")

# Load data from SQLite
def load_sessions():
    connection = sqlite3.connect(DATABASE)

    sessions = pd.read_sql_query("""
        SELECT *
        FROM monitoring_sessions
        ORDER BY session_id DESC
    """, connection)

    connection.close()
    return sessions


def load_ping_results(session_id):
    connection = sqlite3.connect(DATABASE)

    results = pd.read_sql_query("""
        SELECT sequence, checked_at, success, latency_ms
        FROM ping_results
        WHERE session_id = ?
        ORDER BY sequence
    """, connection, params=(session_id,))

    connection.close()
    return results


# Refresh dashboard
if st.button("🔄 Refresh Dashboard"):
    st.rerun()

try:
    sessions = load_sessions()

    if sessions.empty:
        st.warning("No monitoring sessions found. Run network_monitor.py first.")

    else:
        # Monitoring history date filter
        st.subheader("Filter Monitoring History")

        sessions["started_at"] = pd.to_datetime(sessions["started_at"])

        available_dates = sessions["started_at"].dt.date

        col_start, col_end = st.columns(2)

        with col_start:
            start_date = st.date_input(
                "Start date",
                value=available_dates.min()
            )

        with col_end:
            end_date = st.date_input(
                "End date",
                value=available_dates.max()
            )

        if start_date > end_date:
            st.error("Start date cannot be later than end date.")
            st.stop()

        filtered_sessions = sessions[
            (available_dates >= start_date) &
            (available_dates <= end_date)
        ]

        if filtered_sessions.empty:
            st.warning("No monitoring sessions found for this date range.")
            st.stop()

        # Allow users to select a monitoring session
        st.subheader("Select Monitoring Session")

        session_options = filtered_sessions["session_id"].tolist()

        selected_session = st.selectbox(
            "Choose a session:",
            session_options,
            format_func=lambda session_id: (
                f"Session {session_id} - "
                f"{sessions.loc[sessions['session_id'] == session_id, 'host'].iloc[0]}"
            )
        )

        latest = filtered_sessions.loc[
            filtered_sessions["session_id"] == selected_session
        ].iloc[0]

        st.subheader("Latest Monitoring Session")

        # Network health assessment
        packet_loss = latest["packet_loss"]

        st.subheader("Network Health")

        if packet_loss == 0:
            st.success("EXCELLENT - No packet loss detected.")
        elif packet_loss <= 2:
            st.success("GOOD - Very low packet loss.")
        elif packet_loss <= 5:
            st.warning("FAIR - Some packet loss detected.")
        else:
            st.error("POOR - Significant packet loss detected.")

        # Display key statistics
        st.subheader("Network Performance Overview")

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Total Requests",
            int(latest["total_requests"])
        )

        col2.metric(
            "Successful Requests",
            int(latest["successful_requests"])
        )

        col3.metric(
            "Failed Requests",
            int(latest["failed_requests"])
        )

        col4, col5, col6 = st.columns(3)

        col4.metric(
            "Packet Loss",
            f'{latest["packet_loss"]:.1f}%'
        )

        col5.metric(
            "Average Latency",
            f'{latest["average_latency"]:.2f} ms'
            if pd.notna(latest["average_latency"])
            else "N/A"
        )

        col6.metric(
            "Success Rate",
            f'{(latest["successful_requests"] / latest["total_requests"]) * 100:.1f}%'
            if latest["total_requests"] > 0
            else "N/A"
        )

        col7, col8 = st.columns(2)

        col7.metric(
            "Minimum Latency",
            f'{latest["minimum_latency"]} ms'
            if pd.notna(latest["minimum_latency"])
            else "N/A"
        )

        col8.metric(
            "Maximum Latency",
            f'{latest["maximum_latency"]} ms'
            if pd.notna(latest["maximum_latency"])
            else "N/A"
        )

        st.divider()

        # Historical latency chart
        st.subheader("Historical Average Latency")

        history = filtered_sessions.dropna(
            subset=["average_latency"]
        )

        if not history.empty:
            chart_data = history.sort_values("session_id")

            st.line_chart(
                chart_data.set_index("session_id")["average_latency"],
                alt="Average latency by monitoring session"
            )
        else:
            st.info("No latency history available yet.")

        # Latest ping records
        st.subheader("Latest Ping Records")

        ping_data = load_ping_results(int(latest["session_id"]))

        st.dataframe(
            ping_data,
            width="stretch",
            hide_index=True,
            alt="Ping results for the selected monitoring session"
        )

        # Session history
        st.subheader("Monitoring Session History")

        st.dataframe(
            filtered_sessions[
                [
                    "session_id",
                    "host",
                    "started_at",
                    "successful_requests",
                    "failed_requests",
                    "packet_loss",
                    "average_latency"
                ]
            ],
            width="stretch",
            hide_index=True,
            alt="Monitoring session history"
        )

        # Network destination comparison
        st.divider()
        st.subheader("Network Destination Comparison")

        comparison = (
            filtered_sessions.groupby("host")
            .agg(
                monitoring_sessions=("session_id", "count"),
                total_requests=("total_requests", "sum"),
                successful_requests=("successful_requests", "sum"),
                average_latency=("average_latency", "mean"),
                average_packet_loss=("packet_loss", "mean")
            )
            .reset_index()
        )

        st.dataframe(
            comparison,
            width="stretch",
            hide_index=True,
            alt="Aggregated monitoring results by network destination"
        )

        # Compare average latency between destinations
        st.subheader("Average Latency by Destination")

        latency_comparison = comparison.dropna(
            subset=["average_latency"]
        )

        if not latency_comparison.empty:
            st.bar_chart(
                latency_comparison.set_index("host")["average_latency"],
                alt="Average latency for each network destination"
            )
        else:
            st.info("No latency data available for comparison.")

except sqlite3.Error as error:
    st.error(f"Database error: {error}")

except Exception as error:
    st.error(f"Unexpected error: {error}")
