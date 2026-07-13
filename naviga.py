import streamlit as st     
import json
import os
from datetime import datetime, date
import pandas as pd


selected_date = st.session_state.get("selected_date")
selected_type = st.session_state.get("selected_type")
auto_search = st.session_state.get("open_from_analytics", False)

st.set_page_config(
    page_title="Log Reader",
    page_icon="📁",
    layout="wide"
)


#========== CONFIG A FILE ==========
with open("config.json", "r") as file:
    config = json.load(file)

folder_path = config["default_folder"]
ROWS_PER_PAGE = config["ROWS_PER_PAGE"]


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
        radial-gradient(circle at bottom right, #0891b2 0%, transparent 35%);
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
            
/* Pagination */
h1{
    color:#38bdf8 !important;
}
</style>
""", unsafe_allow_html=True)

# -----------------------------
# HEADER
# -----------------------------
st.markdown(
    '<div class="title-box">📁 Log Reader </div>',
    unsafe_allow_html=True
)

# ========== SELECT A FOLDER ==========


def get_folders(folder_path):
    folders =[]
    
    for item in os.listdir(folder_path):
        if os.path.isdir(os.path.join(folder_path,item)):
            folders.append(item)
    return folders
folders = get_folders(folder_path)


#========== TYPE FILTER ==========
# type_options = ["Error", "Info", "Warn"]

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

type_options = ["ERROR", "INFO", "WARN"]

def type_changed():
    selected = st.session_state.type_select

    # Nothing selected -> All
    if not selected:
        st.session_state.type_select = ["All"]
        return

    # If all types are selected manually
    if set(selected) == set(type_options):
        st.session_state.type_select = ["All"]
        return

    # If All + others selected
    if "All" in selected and len(selected) > 1:
        if selected[-1] == "All":
            # User clicked All last
            st.session_state.type_select = ["All"]
        else:
            # User clicked another type
            st.session_state.type_select = [
                x for x in selected if x != "All"
            ]

# -----------------------------
# FILTERS
# -----------------------------
default_date = st.session_state.get("selected_date", date.today())

if st.session_state.get("open_from_analytics", False):
    default_folder = [st.session_state.get("selected_folder")]
    default_type = [st.session_state.get("selected_type")]
else:
    default_folder = ["All"]
    default_type = ["All"]

if st.session_state.get("open_from_analytics", False):

    st.session_state["folder_select"] = default_folder
    st.session_state["type_select"] = default_type


col1,col2,col3,col4,col5 = st.columns([2,2,2,2,1])
with col1:
    date_from = st.date_input(
    "From Date",
    value=default_date,
    format="YYYY/MM/DD",
    help="Select a date from the calendar or enter it as YYYY/MM/DD."
    
)

with col2:
    date_to = st.date_input(
    "To Date",
    value=default_date,
    format="YYYY/MM/DD",
    help="Select a date from the calendar or enter it as YYYY/MM/DD."
)
with col3:
    folder = st.multiselect(
        "Select Folder",
        ["All"] + folders,
        default=default_folder,
        key="folder_select",
        on_change=folder_changed
    )
with col4:
   
    log_type = st.multiselect(
    "TYPE",
    ["All"] + type_options,
    default=default_type,
    key="type_select",
    on_change=type_changed
)
    
# Folder filter
if not folder or "All" in folder:
    folders_to_search = folders
else:
    folders_to_search = folder

# Type filter
if not log_type or "All" in log_type:
    types_to_search = []
else:
    types_to_search = log_type

with col5:
    st.write("")
    st.write("")
    search_clicked = st.button("Search")

    if auto_search:
        search_clicked = True
        st.session_state["open_from_analytics"] = False

        

#========== SEARCH SECTION ==========
if search_clicked:


    if date_from > date_to:
        st.error("Invalid date range!")
        st.stop()
    else:

        results = []

        for folder in folders_to_search:        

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

                                for line in f:  # (line reading)

                                    # TYPE FILTER    (filter by log type)
                                    if types_to_search:  

                                        match_found = False

                                        for log_type in types_to_search:  

                                            if f"| {log_type.upper()} |" in line.upper():
                                                match_found = True
                                                break

                                        if not match_found:
                                            continue

                                    parts = [x.strip() for x in line.split(" | ")]
                                    source = parts[2].strip()

                                    if len(parts) >= 4:       #(filter by date range)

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
                                            os.path.basename(root),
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
            st.session_state.pop("selected_date", None)
            st.session_state.pop("selected_type", None)
            
            if selected_date:
                df = df[
                    pd.to_datetime(df["DATE"].str[:8], format="%Y%m%d").dt.date == selected_date
                ]

            if selected_type:
                df = df[df["Log Type"] == selected_type]

           # Save DataFrame
            st.session_state["result_df"] = df

            # Reset page when new search is performed
            st.session_state.page = 1

        else:
            st.warning("⚠️ No matching logs found.")

            # Remove previous search results
            if "result_df" in st.session_state:
                del st.session_state["result_df"]

            if "page" in st.session_state:
                del st.session_state["page"]


# ================= DASHBOARD =================

if "result_df" in st.session_state:

    df = st.session_state["result_df"]

    total_logs = len(df)
    total_error = len(df[df["Log Type"].str.upper() == "ERROR"])
    total_warn = len(df[df["Log Type"].str.upper() == "WARN"])
    total_info = len(df[df["Log Type"].str.upper() == "INFO"])

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("📄 Total Logs", total_logs)
    col2.metric("ℹ️ Info", total_info)
    col3.metric("⚠️ Warn", total_warn)
    col4.metric("❌ Errors", total_error)

   #==== PAGINATION ====
    total_pages = max(
        1,
        (len(df) + ROWS_PER_PAGE - 1) // ROWS_PER_PAGE
    )

    if "page" not in st.session_state:
        st.session_state.page = 1

    col1, col2, col3 = st.columns([1, 2, 1])

    with col1:
        if st.button("⬅ Previous"):
            if st.session_state.page > 1:
                st.session_state.page -= 1

    with col3:
        if st.button("Next ➡"):
            if st.session_state.page < total_pages:
                st.session_state.page += 1

    with col2:
        st.markdown(
            f"<center><h4>Page {st.session_state.page} of {total_pages}</h4></center>",
            unsafe_allow_html=True
        )

    start_idx = (st.session_state.page - 1) * ROWS_PER_PAGE
    end_idx = start_idx + ROWS_PER_PAGE

    page_df = df.iloc[start_idx:end_idx]



    if "page" not in st.session_state:
        st.session_state.page = 1
    st.markdown("""
    <style>

    /* Keep dataframe toolbar visible */
    [data-testid="stDataFrame"] [data-testid="stElementToolbar"] {
        opacity: 1 !important;
        visibility: visible !important;
        display: flex !important;
    }

    /* Keep toolbar visible even when not hovering */
    [data-testid="stDataFrame"] .stElementToolbar {
        opacity: 1 !important;
        visibility: visible !important;
    }

    </style>
    """, unsafe_allow_html=True)
    st.markdown("""
    <h3 style='
    text-align:center;
    background: linear-gradient(
        90deg,
        #2563eb,
        #7c3aed
    );
    color:white;
    padding:10px;
    border-radius:10px;'>
    📊Results
    </h3>
    """, unsafe_allow_html=True)


    st.dataframe(
        page_df,
        use_container_width=True
        # hide_index=True
    )
