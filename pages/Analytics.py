import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import json
import os
from datetime import datetime, date

st.set_page_config(
    page_title="Analytics Dashboard",
    page_icon="📊",
    layout="wide"
)


with open("config.json", "r") as file:
        config = json.load(file)
folder_path = config["default_folder"]

# -----------------------------
# CUSTOM CSS
# -----------------------------
st.markdown("""
<style>


            
/* Main Background */
.stApp{
    background:
        radial-gradient(circle at top left, #1e3a8a 0%, transparent 35%),
        radial-gradient(circle at top right, #7c3aed 0%, transparent 35%),
        radial-gradient(circle at bottom left, #0891b2 0%, transparent 35%),
        radial-gradient(circle at bottom right, #0891b2 0%, transparent 35%)
        #020617;
}

/* Header */
.title-box{
    background: linear-gradient(
        90deg,
        #2563eb,
        #7c3aed,
        #ec4899
    );

    color:white;
    padding:25px;
    border-radius:20px;
    text-align:center;
    font-size:48px;
    font-weight:bold;

    box-shadow:
        0px 0px 20px rgba(124,58,237,0.5);
}

# /* Labels */
# label,
# .stDateInput label,
# .stMultiSelect label{
#     color:#38bdf8 !important;
#     font-size:18px !important;
#     font-weight:bold !important;
#     text-transform:uppercase;
# }

   div[data-testid="stWidgetLabel"] label{
    color:#38bdf8 !important;
    font-size:16px !important;
    font-weight:bold !important;
}         

/* Date Box */
.stDateInput input{
    background:#1e293b !important;
    color:#f8fafc !important;
    border:2px solid #38bdf8 !important;
    border-radius:10px !important;
            
}
/* Select Folder & Type Box */
div[data-testid="stMultiSelect"] > div {
    background: #1e293b !important;
    border: 2px solid #38bdf8 !important;
    border-radius: 10px !important;
}

/* Focus effect */
div[data-testid="stMultiSelect"] > div:focus-within {
    border: 2px solid #38bdf8 !important;
    box-shadow: 0 0 8px #38bdf8 !important;
}

/* Text color */
div[data-testid="stMultiSelect"] span {
    color: white !important;
}

/* Dropdown */
.stMultiSelect{
    color:white !important;
}

/* Search Button */
.stButton > button{
    background: linear-gradient(
        90deg,
        #2563eb,
        #7c3aed
    );

    color:white;
    border:none;
    border-radius:12px;
    font-size:18px;
    font-weight:bold;
    height:50px;

    box-shadow:
        0px 0px 15px rgba(124,58,237,0.4);
}

.stButton > button:hover{
    background: linear-gradient(
        90deg,
        #7c3aed,
        #ec4899
    );

    transform:scale(1.05);
}
</style>
""", unsafe_allow_html=True)

st.markdown(
    """
    <div class="title-box">
        📊 Analytics Dashboard
    </div>
    """,
    unsafe_allow_html=True
)
# ========== SELECT A FOLDER ==========

def get_folders(folder_path):
    folders = []

    for item in os.listdir(folder_path):
        if os.path.isdir(os.path.join(folder_path, item)):
            folders.append(item)

    return folders


folders = get_folders(folder_path)


# Handle "All" selection
def folder_changed():
    selected = st.session_state.folder_select

    # Nothing selected -> All
    if not selected:
        st.session_state.folder_select = ["All"]
        return

    # If all folders are selected manually
    if set(selected) == set(folders):
        st.session_state.folder_select = ["All"]
        return

    # If All + others selected
    if "All" in selected and len(selected) > 1:
        if selected[-1] == "All":
            # User clicked All last
            st.session_state.folder_select = ["All"]
        else:
            # User clicked another folder
            st.session_state.folder_select = [
                x for x in selected if x != "All"
            ]


# -----------------------------
# FILTERS
# -----------------------------
col1, col2, col3, col4 = st.columns([2, 2, 2, 1])

with col1:
    date_from = st.date_input(
        "DATE FROM",
        value=date.today(),
        format="YYYY/MM/DD",
        help="Select a date from the calendar or enter it as YYYY/MM/DD."
    )

with col2:
    date_to = st.date_input(
        "DATE TO",
        value=date.today(),
        format="YYYY/MM/DD",
        help="Select a date from the calendar or enter it as YYYY/MM/DD."
    )

with col3:
    folder = st.multiselect(
        "SELECT FOLDER",
        ["All"] + folders,
        default=["All"],
        key="folder_select",
        on_change=folder_changed
    )

# Folder filter
if not folder or "All" in folder:
    folders_to_search = folders
else:
    folders_to_search = folder


with col4:
    st.write("")
    st.write("")
    search_clicked = st.button(
        "🔍 Search",
        use_container_width=True
    )
    

if search_clicked or st.session_state.get("search_done", False):
    st.session_state["search_done"] = True

    if date_from > date_to:
        st.error("Invalid date range!")
        st.stop()
    else:

        results = []

        for folder in folders_to_search:        #ALL SECTION (selcted_folders=> Folders_to_search)=

            folder_full_path = os.path.join(folder_path, folder)

            for root, dirs, files in os.walk(folder_full_path):

                for file in files:

                    if ".log" in file.lower():

                        file_path = os.path.join(root, file)

                        try:

                            with open(
                                file_path,
                                "r",
                                encoding="utf-8",
                                errors="ignore"
                            ) as f:

                                for line in f:


                                    parts = [x.strip() for x in line.split(" | ")]
                                    source = parts[2].strip()

                                    if len(parts) >= 4:

                                        try:
                                            log_date = datetime.strptime(
                                                parts[0][:8],
                                                "%Y%m%d"
                                            ).date()

                                            if (
                                                log_date < date_from
                                                or
                                                log_date > date_to
                                            ):
                                                continue

                                        except Exception:
                                            continue
                                        session = ""
                                        method = ""
                                        details = ""
                                        if source == "Core.Application.WebApi.ApiControllerBase":
                                            import json

                                            try:
                                                data = json.loads(parts[3])

                                                session = data.get("SessionKey", "")
                                                method = data.get("Context", {}).get("Method", "")
                                                details = data.get("Message", "")

                                            except Exception:
                                                
                                                details = parts[3]

                                        elif source == "Instrumentation_Request_Log":
                                            extra = [x.strip() for x in parts[3].split("|")]

                                            session = extra[0] if len(extra) >= 1 else ""
                                            method = extra[1] if len(extra) >= 2 else ""
                                            details = parts[3]
                                        else:
                                           details = parts[3] if len(parts) > 3 else ""

                                    
                                        results.append([
                                            parts[0],
                                            parts[1],
                                            folder,
                                            session,
                                            method,
                                            details
                                        ])

                        except Exception as e:
                            st.error(f"Error reading {file}: {e}")

        if results:

            df = pd.DataFrame(
                results,
                columns=[
                    "DATE",
                    "Log Type",
                    "Source",
                    "Session",
                    "Method",
                    "Details"
                ]
            )

           # Save DataFrame
            st.session_state["result_df"] = df

            # Reset page when new search is performed
            st.session_state.page = 1

            # -----------------------------
            # PREPARE GRAPH DATA
            # ----------------------------

            df["Graph Date"] = pd.to_datetime(
                df["DATE"].str[:8],
                format="%Y%m%d"
            )
            # Overall graph
            overall_graph_df = (
                df.groupby(["Graph Date", "Log Type"])
                .size()
                .unstack(fill_value=0)
                .reset_index()
            )

            fig = go.Figure()

            colors = {
                "ERROR": "red",
                "WARN": "orange",
                "INFO": "green"
            }

            for log_type in ["ERROR", "WARN", "INFO"]:
                if log_type in overall_graph_df.columns:
                    fig.add_trace(
                        go.Scatter(
                            x=overall_graph_df["Graph Date"],
                            y=overall_graph_df[log_type],
                            mode="lines+markers",
                            name=log_type,
                            line=dict(color=colors[log_type], width=3)
                        )
                    )

            fig.update_layout(
                title="Overall Daily Log Trend",
                template="plotly_dark",
                height=550,
                hovermode="x unified",
                xaxis_title="Date",
                yaxis_title="Log Count"
            )

            st.plotly_chart(
                fig,
                use_container_width=True,
                key="overall_daily_trend"
            )

            st.divider()

            # Draw one graph for each selected folder
            cols = st.columns(2)
            for i, current_folder in enumerate(folders_to_search):
                with cols[i % 2]:
              

                    folder_df = df[df["Source"] == current_folder]

                    if folder_df.empty:
                        continue

                    graph_df = (
                        folder_df
                        .groupby(["Graph Date", "Log Type"])
                        .size()
                        .unstack(fill_value=0)
                        .reset_index()
                    )

                    st.markdown(f"## 📂 {current_folder}")

                    fig = go.Figure()

                    colors = {
                        "ERROR": "red",
                        "WARN": "orange",
                        "INFO": "green"
                    }

                    for log_type in ["ERROR", "WARN", "INFO"]:
                        if log_type in graph_df.columns:
                            fig.add_trace(
                                go.Scatter(
                                    x=graph_df["Graph Date"],
                                    y=graph_df[log_type],
                                    mode="lines+markers",
                                    name=log_type,
                                    line=dict(color=colors[log_type], width=3)
                                )
                            )

                    fig.update_layout(
                        title=f"{current_folder} Daily Log Trend",
                        template="plotly_dark",
                        height=300,
                        width=600,
                        hovermode="x unified",
                        xaxis_title="Date",
                        yaxis_title="Log Count",
                        legend_title="Log Type",
                        xaxis=dict(showgrid=False),
                        yaxis=dict(showgrid=True)
                    )
                    
                    event = st.plotly_chart(
                        fig,
                        use_container_width=False,
                        key=f"graph_{current_folder}",
                        on_select="rerun",
                        selection_mode="points",
                    )
                    
                    
                    # Handle click
                    if event and event.selection.points:

                        point = event.selection.points[0]

                        curve = point["curve_number"]
                        point_index = point["point_index"]

                        selected_type = fig.data[curve].name
                        selected_date = graph_df.iloc[point_index]["Graph Date"].date()

                        st.session_state["selected_date"] = selected_date
                        st.session_state["selected_type"] = selected_type
                        st.session_state["selected_folder"] = current_folder
                        st.session_state["open_from_analytics"] = True

                        st.switch_page("naviga.py")

                    st.divider()
        else:
                st.warning("⚠️ No matching logs found.")    