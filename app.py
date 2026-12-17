
import streamlit as st
import os
import shutil
import pandas as pd
from datetime import datetime

# ================= PAGE CONFIG =================
st.set_page_config(
    page_title="File System Analyzer",
    page_icon="📁",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ================= CUSTOM DESIGN =================
st.markdown("""
<style>
.stApp {
    background: #F1F0FA;
    color: #292541;
}

.block-container {
    padding: 1.5rem 2rem;
    max-width: 1600px;
}

h1, h2, h3, h4 {
    color: #302957 !important;
}

p, label {
    color: #514D66;
}

/* Sidebar */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #30245F, #51418D);
}

section[data-testid="stSidebar"] * {
    color: white !important;
}

/* Header */
.top-header {
    background: linear-gradient(120deg, #FFFFFF, #E8E1FF);
    padding: 25px;
    border-radius: 18px;
    border: 1px solid #DDD4FF;
    margin-bottom: 22px;
    box-shadow: 0 5px 15px rgba(70,50,130,0.07);
}

.top-header h1 {
    color: #39266E !important;
    font-size: 32px;
    margin: 0;
}

.top-header p {
    color: #71668F;
    margin: 7px 0 0 0;
}

/* Category cards */
.category-card {
    border-radius: 16px;
    padding: 20px;
    min-height: 125px;
    color: white !important;
    margin-bottom: 12px;
    box-shadow: 0 7px 15px rgba(50,40,90,0.12);
}

.category-card h3 {
    color: white !important;
    font-size: 19px;
    margin: 10px 0 5px 0;
}

.category-card p {
    color: white !important;
    margin: 0;
    font-size: 13px;
}

.category-card .emoji {
    font-size: 26px;
}

.documents {
    background: linear-gradient(135deg, #8061E9, #5736BD);
}

.other {
    background: linear-gradient(135deg, #20BFA9, #118B83);
}

/* Panels */
.panel {
    background: white;
    border: 1px solid #E7E3F4;
    border-radius: 16px;
    padding: 18px;
    margin-bottom: 15px;
}

.panel-title {
    font-size: 17px;
    font-weight: 750;
    color: #392D69;
    margin-bottom: 12px;
}

/* Metrics */
div[data-testid="stMetric"] {
    background: white;
    border: 1px solid #E5DFF5;
    border-left: 5px solid #8967E8;
    padding: 15px;
    border-radius: 13px;
    box-shadow: 0 4px 12px rgba(70,50,130,0.05);
}

div[data-testid="stMetricLabel"] {
    color: #625A7C !important;
}

div[data-testid="stMetricValue"] {
    color: #6946C6 !important;
    font-weight: 800;
}

/* Buttons */
.stButton button,
.stDownloadButton button {
    background: linear-gradient(100deg, #7854D9, #5939B6) !important;
    color: white !important;
    border: none !important;
    border-radius: 9px !important;
    min-height: 40px;
}

.stButton button p,
.stDownloadButton button p {
    color: white !important;
}

/* Inputs */
.stTextInput input,
.stSelectbox div[data-baseweb="select"] {
    background: white !important;
    color: #292541 !important;
    border-radius: 9px !important;
}

.stTextInput label,
.stSelectbox label {
    color: #39334F !important;
}

/* Tables */
div[data-testid="stDataFrame"] {
    background: white;
    border-radius: 12px;
}

/* Progress */
.stProgress > div > div {
    background: linear-gradient(90deg, #8D65EB, #20BFA9);
}

/* Footer */
.footer {
    text-align: center;
    color: #858096;
    padding: 20px;
    font-size: 12px;
}

hr {
    border-color: #E7E2F0;
}
</style>
""", unsafe_allow_html=True)


# ================= SESSION STATE =================
if "files" not in st.session_state:
    st.session_state.files = None

if "folders" not in st.session_state:
    st.session_state.folders = 0

if "scanned_path" not in st.session_state:
    st.session_state.scanned_path = ""


# ================= FILE CATEGORY =================
def get_category(extension):

    ext = extension.lower()

    document_extensions = [
        ".pdf", ".doc", ".docx", ".txt",
        ".ppt", ".pptx", ".xls", ".xlsx",
        ".csv", ".rtf", ".odt", ".ods"
    ]

    if ext in document_extensions:
        return "Documents"

    return "Other Files"


# ================= FILE SCANNER =================
def scan_folder(folder):

    records = []
    folder_count = 0

    for root, dirs, filenames in os.walk(folder):

        folder_count += len(dirs)

        for filename in filenames:

            path = os.path.join(root, filename)

            try:
                info = os.stat(path)
                extension = os.path.splitext(filename)[1]

                records.append({
                    "Name": filename,
                    "Type": extension.lower() or "No Extension",
                    "Category": get_category(extension),
                    "Size (KB)": round(info.st_size / 1024, 2),
                    "Modified": datetime.fromtimestamp(info.st_mtime),
                    "Read": os.access(path, os.R_OK),
                    "Write": os.access(path, os.W_OK),
                    "Execute": os.access(path, os.X_OK),
                    "Path": path
                })

            except (OSError, PermissionError):
                continue

    return records, folder_count


# ================= DRIVE INFORMATION =================
def get_drive_path(folder):

    absolute_path = os.path.abspath(folder)
    drive = os.path.splitdrive(absolute_path)[0]

    if drive:
        return drive + os.sep

    return absolute_path


def get_disk_info(folder):

    drive_path = get_drive_path(folder)
    return shutil.disk_usage(drive_path)


# ================= SIDEBAR =================
st.sidebar.markdown(
    "<h2 style='color:white!important'>📁 FileSpace</h2>",
    unsafe_allow_html=True
)

st.sidebar.caption("SMART FILE MANAGEMENT")
st.sidebar.divider()

page = st.sidebar.radio(
    "NAVIGATION",
    [
        "🏠 Dashboard",
        "📂 All Files",
        "💽 Storage Analysis",
        "ℹ️ About Project"
    ]
)

st.sidebar.divider()
st.sidebar.markdown("### 📁 Select Folder")

default_path = os.path.join(
    os.path.expanduser("~"),
    "Desktop"
)

if not os.path.isdir(default_path):
    default_path = os.path.expanduser("~")

folder_path = st.sidebar.text_input(
    "Folder path",
    value=st.session_state.scanned_path or default_path
)

if st.sidebar.button("🔍 Scan Folder", use_container_width=True):

    if os.path.isdir(folder_path):

        with st.spinner("Scanning files and folders..."):

            records, folder_count = scan_folder(folder_path)

            st.session_state.files = records
            st.session_state.folders = folder_count
            st.session_state.scanned_path = os.path.abspath(folder_path)

        st.sidebar.success("Scan completed!")
        st.rerun()

    else:
        st.sidebar.error("Invalid folder path.")

st.sidebar.divider()

st.sidebar.caption("Python • Streamlit • OS Mini Project")


# ================= HEADER =================
st.markdown("""
<div class="top-header">
    <h1>📁 File System Analyzer</h1>
    <p>Analyze files, explore folders and monitor your disk storage.</p>
</div>
""", unsafe_allow_html=True)


# ================= WELCOME PAGE =================
if st.session_state.files is None:

    st.markdown("## Welcome to FileSpace 👋")

    st.write(
        "Select a folder from the sidebar and click Scan Folder "
        "to analyze your files."
    )

    a, b, c = st.columns(3)

    a.metric("01", "File Analysis")
    b.metric("02", "Storage Monitoring")
    c.metric("03", "Smart File Search")

    st.info("Your file information will appear here after scanning.")


# ================= AFTER SCANNING =================
else:

    df = pd.DataFrame(st.session_state.files)

    total_files = len(df)
    total_folders = st.session_state.folders

    total_size = (
        df["Size (KB)"].sum()
        if total_files else 0
    )

    # ================= DASHBOARD =================
    if page == "🏠 Dashboard":

        st.markdown("### 📊 DASHBOARD OVERVIEW")

        # Category counts
        counts = (
            df["Category"].value_counts().to_dict()
            if total_files else {}
        )

        sizes = (
            df.groupby("Category")["Size (KB)"].sum().to_dict()
            if total_files else {}
        )

        # Category cards
        c1, c2 = st.columns(2)

        categories = [
            ("Documents", "📄", "documents"),
            ("Other Files", "📁", "other")
        ]

        for col, (name, emoji, color) in zip(
            [c1, c2], categories
        ):

            count = counts.get(name, 0)
            size = sizes.get(name, 0)

            with col:

                st.markdown(f"""
                <div class="category-card {color}">
                    <div class="emoji">{emoji}</div>
                    <h3>{name}</h3>
                    <p>{count:,} Files | {size / 1024:.2f} MB</p>
                </div>
                """, unsafe_allow_html=True)

        # File summary and activity
        left, right = st.columns([1.5, 1])

        with left:

            st.markdown(
                '<div class="panel"><div class="panel-title">'
                '📈 FILE ACTIVITY</div>',
                unsafe_allow_html=True
            )

            if total_files:

                activity = df.copy()

                activity["Month"] = (
                    activity["Modified"].dt.to_period("M").astype(str)
                )

                activity_chart = (
                    activity.groupby("Month")
                    .size()
                    .reset_index(name="Files")
                    .sort_values("Month")
                    .tail(8)
                )

                st.bar_chart(
                    activity_chart.set_index("Month")
                )

            else:
                st.info("No file activity available.")

            st.markdown("</div>", unsafe_allow_html=True)

        with right:

            st.markdown(
                '<div class="panel"><div class="panel-title">'
                '📋 FILE SUMMARY</div>',
                unsafe_allow_html=True
            )

            st.metric("📄 Total Files", f"{total_files:,}")
            st.metric("📁 Total Folders", f"{total_folders:,}")
            st.metric("💾 Total File Size", f"{total_size / 1024:.2f} MB")

            st.markdown("</div>", unsafe_allow_html=True)

        # Storage information
        st.markdown("### 💽 STORAGE INFORMATION")

        try:

            disk = get_disk_info(st.session_state.scanned_path)

            total_gb = disk.total / (1024 ** 3)
            used_gb = disk.used / (1024 ** 3)
            free_gb = disk.free / (1024 ** 3)

            s1, s2, s3 = st.columns(3)

            s1.metric("Total Space", f"{total_gb:.2f} GB")
            s2.metric("Used Space", f"{used_gb:.2f} GB")
            s3.metric("Free Space", f"{free_gb:.2f} GB")

            percent = (
                disk.used / disk.total
                if disk.total else 0
            )

            st.progress(percent)

            st.caption(
                f"Drive: {get_drive_path(st.session_state.scanned_path)}"
                f" | Storage Used: {percent * 100:.2f}%"
            )

            if st.button("🔄 Refresh Storage"):

                st.rerun()

        except OSError:
            st.warning("Unable to read disk information.")

        # Recently modified files
        st.markdown("### 🕒 RECENTLY MODIFIED FILES")

        if total_files:

            recent = (
                df.sort_values("Modified", ascending=False)
                .head(7)
                .copy()
            )

            recent["Modified"] = recent["Modified"].dt.strftime(
                "%d-%m-%Y %H:%M"
            )

            st.dataframe(
                recent[
                    ["Name", "Category", "Size (KB)", "Modified"]
                ],
                use_container_width=True,
                hide_index=True
            )

        else:
            st.info("No files found in this folder.")

        # File preview
        st.markdown("### 🔍 FILE DETAILS")

        if total_files:

            selected = st.selectbox(
                "Select a file",
                df["Path"].tolist(),
                format_func=lambda x: os.path.basename(x)
            )

            item = df[df["Path"] == selected].iloc[0]

            p1, p2, p3 = st.columns(3)

            p1.metric("File Type", item["Type"])
            p2.metric("File Size", f'{item["Size (KB)"]} KB')
            p3.metric("Category", item["Category"])

            st.caption("File Location: " + selected)


    # ================= ALL FILES =================
    elif page == "📂 All Files":

        st.markdown("### 📂 ALL FILES")

        search = st.text_input(
            "🔎 Search by file name",
            placeholder="Enter file name..."
        )

        c1, c2 = st.columns(2)

        with c1:

            category_filter = st.selectbox(
                "Filter by category",
                ["All", "Documents", "Other Files"]
            )

        with c2:

            sort_by = st.selectbox(
                "Sort files by",
                ["Name", "Size (KB)", "Modified"]
            )

        result = df.copy()

        if search:

            result = result[
                result["Name"].str.contains(
                    search,
                    case=False,
                    na=False
                )
            ]

        if category_filter != "All":

            result = result[
                result["Category"] == category_filter
            ]

        if sort_by == "Name":

            result = result.sort_values("Name")

        elif sort_by == "Size (KB)":

            result = result.sort_values(
                "Size (KB)",
                ascending=False
            )

        else:

            result = result.sort_values(
                "Modified",
                ascending=False
            )

        st.caption(f"Found {len(result):,} files")

        if not result.empty:

            display_df = result.copy()

            display_df["Modified"] = (
                display_df["Modified"].dt.strftime(
                    "%d-%m-%Y %H:%M"
                )
            )

            st.dataframe(
                display_df[
                    ["Name", "Type", "Category", "Size (KB)", "Modified"]
                ],
                use_container_width=True,
                hide_index=True
            )

            csv = result.to_csv(index=False).encode("utf-8")

            st.download_button(
                "⬇️ Download File Report",
                csv,
                "file_report.csv",
                "text/csv"
            )

            st.divider()

            st.markdown("### 🔐 FILE PERMISSIONS")

            selected = st.selectbox(
                "Choose file",
                result["Path"].tolist(),
                format_func=lambda x: os.path.basename(x)
            )

            item = result[result["Path"] == selected].iloc[0]

            a, b, c = st.columns(3)

            a.metric("Read", "Yes" if item["Read"] else "No")
            b.metric("Write", "Yes" if item["Write"] else "No")
            c.metric("Execute", "Yes" if item["Execute"] else "No")

        else:

            st.info("No matching files found.")


    # ================= STORAGE ANALYSIS =================
    elif page == "💽 Storage Analysis":

        st.markdown("### 💽 STORAGE ANALYSIS")

        try:

            disk = get_disk_info(st.session_state.scanned_path)

            total_gb = disk.total / (1024 ** 3)
            used_gb = disk.used / (1024 ** 3)
            free_gb = disk.free / (1024 ** 3)

            a, b, c = st.columns(3)

            a.metric("Total Capacity", f"{total_gb:.2f} GB")
            b.metric("Used Space", f"{used_gb:.2f} GB")
            c.metric("Free Space", f"{free_gb:.2f} GB")

            percent = (
                disk.used / disk.total
                if disk.total else 0
            )

            st.markdown("#### Storage Utilization")

            st.progress(percent)

            st.write(f"Drive Usage: {percent * 100:.2f}%")

            st.caption(
                f"Scanned folder is located on: "
                f"{get_drive_path(st.session_state.scanned_path)}"
            )

            if st.button("🔄 Refresh Disk Information"):

                st.rerun()

        except OSError:

            st.error("Unable to read disk information.")

        st.divider()

        st.markdown("### 📊 FILE CATEGORY BREAKDOWN")

        if total_files:

            category_summary = (
                df.groupby("Category")["Size (KB)"]
                .sum()
                .sort_values(ascending=False)
            )

            st.bar_chart(category_summary)

        else:

            st.info("No files to analyze.")


    # ================= ABOUT PROJECT =================
    elif page == "ℹ️ About Project":

        st.markdown("### ℹ️ ABOUT FILE SYSTEM ANALYZER")

        st.write(
            "File System Analyzer is an Operating System mini project "
            "developed using Python and Streamlit."
        )

        st.markdown("#### Main Features")

        st.write("""
        - File and folder information
        - File search
        - File sorting
        - Disk usage analysis
        - File permission checking
        - CSV report generation
        - File category analysis
        - Recently modified files
        """)

        st.markdown("#### Technologies Used")

        st.write(
            "Python | Streamlit | Pandas | OS Module | Shutil Module"
        )


# ================= FOOTER =================
st.markdown("""
<div class="footer">
    FILE SYSTEM ANALYZER • OPERATING SYSTEM MINI PROJECT
    <br>
    Developed with Python and Streamlit
</div>
""", unsafe_allow_html=True)
