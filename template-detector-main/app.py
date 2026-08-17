import streamlit as st
import pandas as pd
import tempfile, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from extractor import extract
from checker import load_master_list, check

# Set layout config
st.set_page_config(
    page_title="Alcon QMS - Outdated Template Detector",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom Injected CSS for professional Slate-Dark theme and UX
st.markdown(
    """
    <style>
    /* Header background override to match slate-dark theme */
    [data-testid="stHeader"] {
        background-color: #0B0F19 !important;
        background: #0B0F19 !important;
    }

    /* Dark mode background override */
    .stApp {
        background-color: #0B0F19;
        color: #F3F4F6;
        font-family: 'Inter', -apple-system, sans-serif;
    }
    
    /* Sidebar adjustments */
    [data-testid="stSidebar"] {
        background-color: #111827;
        border-right: 1px solid #1F2937;
    }
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] h2,
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] h3 {
        color: #3B82F6;
        font-weight: 700;
    }
    
    /* Custom cards */
    .metric-card {
        background-color: #1F2937;
        border: 1px solid #374151;
        border-radius: 8px;
        padding: 18px;
        text-align: center;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06);
        margin-bottom: 12px;
    }
    .metric-card h4 {
        margin: 0;
        color: #9CA3AF;
        font-size: 13px;
        font-weight: 500;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }
    .metric-card p {
        margin: 8px 0 0 0;
        color: #F3F4F6;
        font-size: 20px;
        font-weight: 700;
    }

    /* Custom badges */
    .badge {
        display: inline-block;
        padding: 4px 8px;
        border-radius: 4px;
        font-size: 11px;
        font-weight: 700;
        text-align: center;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }
    .badge-pass { background-color: #064E3B; color: #34D399; border: 1px solid #059669; }
    .badge-warn { background-color: #78350F; color: #FBBF24; border: 1px solid #D97706; }
    .badge-fail { background-color: #7F1D1D; color: #FCA5A5; border: 1px solid #DC2626; }
    .badge-flag { background-color: #1E3A8A; color: #93C5FD; border: 1px solid #2563EB; }

    /* Custom Alert Boxes */
    .custom-alert {
        padding: 20px;
        border-radius: 8px;
        margin-top: 15px;
        margin-bottom: 20px;
        border-left: 6px solid;
        box-shadow: 0 4px 6px -1px rgba(0,0,0,0.2);
    }
    .alert-pass {
        background-color: #062F21;
        border-color: #10B981;
        color: #E6FDF4;
    }
    .alert-warn {
        background-color: #2B1D0C;
        border-color: #F59E0B;
        color: #FFFBEB;
    }
    .alert-fail {
        background-color: #2E1216;
        border-color: #EF4444;
        color: #FEF2F2;
    }
    .alert-flag {
        background-color: #0C2540;
        border-color: #38BDF8;
        color: #F0F9FF;
    }

    /* Sidebar quick lookup block */
    .search-row {
        padding: 12px;
        background-color: #1F2937;
        border-radius: 8px;
        margin-top: 10px;
        border: 1px solid #374151;
        border-left: 4px solid #3B82F6;
    }
    
    /* Batch table design */
    .custom-table {
        width: 100%;
        border-collapse: collapse;
        margin: 15px 0;
        font-size: 14px;
        box-shadow: 0 4px 6px -1px rgba(0,0,0,0.1);
        border-radius: 8px;
        overflow: hidden;
    }
    .custom-table th {
        background-color: #1F2937;
        color: #9CA3AF;
        padding: 12px 16px;
        text-align: left;
        font-weight: 600;
        border-bottom: 2px solid #374151;
    }
    .custom-table td {
        padding: 12px 16px;
        border-bottom: 1px solid #374151;
        background-color: #111827;
        color: #E5E7EB;
        vertical-align: middle;
    }
    .custom-table tr:hover td {
        background-color: #1F2937;
    }

    /* Decision logic steps */
    .step-card {
        background-color: #111827;
        border: 1px dashed #4B5563;
        border-radius: 8px;
        padding: 15px;
        margin-bottom: 10px;
    }
    .step-number {
        font-weight: 800;
        color: #3B82F6;
        margin-right: 8px;
    }

    /* Header styling */
    .logo-container {
        display: flex;
        align-items: center;
        gap: 15px;
        margin-bottom: 5px;
    }
    .alcon-brand {
        color: #2563EB;
        font-weight: 800;
        letter-spacing: 2px;
    }

    /* File Uploader Custom Styling for Dark Mode compatibility */
    [data-testid="stFileUploader"] {
        background-color: #1F2937 !important;
        border: 1px solid #374151 !important;
        border-radius: 8px !important;
        padding: 15px !important;
        color: #F3F4F6 !important;
        margin-top: 10px !important;
    }
    [data-testid="stFileUploader"] section {
        background-color: #111827 !important;
        border: 1px dashed #4B5563 !important;
        border-radius: 6px !important;
        padding: 20px !important;
    }
    /* Upload Button styling to ensure text is readable */
    [data-testid="stFileUploader"] button {
        background-color: #2563EB !important;
        color: #FFFFFF !important;
        border: none !important;
        border-radius: 4px !important;
        font-weight: 600 !important;
        padding: 8px 16px !important;
        transition: all 0.2s ease !important;
    }
    [data-testid="stFileUploader"] button:hover {
        background-color: #1D4ED8 !important;
        box-shadow: 0 4px 12px rgba(37, 99, 235, 0.3) !important;
    }
    /* Make format info / constraint labels beneath the upload button visible */
    [data-testid="stFileUploader"] span, 
    [data-testid="stFileUploader"] div,
    [data-testid="stFileUploader"] small {
        color: #9CA3AF !important;
    }
    
    /* Widget labels (lookup prompts, file titles) styling */
    [data-testid="stWidgetLabel"] p {
        color: #E5E7EB !important;
        font-weight: 500 !important;
        font-size: 14px !important;
    }
    
    /* Tabs selector text legibility styling in Dark Mode */
    button[data-baseweb="tab"] p {
        color: #9CA3AF !important;
        font-size: 14px !important;
        font-weight: 500 !important;
        transition: color 0.2s ease !important;
    }
    button[data-baseweb="tab"][aria-selected="true"] p {
        color: #3B82F6 !important;
        font-weight: 700 !important;
    }
    button[data-baseweb="tab"]:hover p {
        color: #E5E7EB !important;
    }
    </style>
    """,
    unsafe_allow_html=True
)

# Header Section
st.markdown(
    """
    <div class="logo-container">
        <h1 style="margin: 0; font-size: 28px;">
            <span class="alcon-brand">Alcon</span> QMS
        </h1>
        <div style="background-color: #1E2937; color: #9CA3AF; padding: 4px 10px; border-radius: 12px; font-size: 11px; font-weight: 600;">
            FDA COMPLIANCE RUNTIME
        </div>
    </div>
    <div style="color: #9CA3AF; font-size: 14px; margin-bottom: 25px;">
        Deterministic document validation engine to verify template currency in regulated device manufacturing.
    </div>
    """,
    unsafe_allow_html=True
)

# Load Master List in Sidebar
with st.sidebar:
    st.markdown("## 📋 QMS Master Register")
    default_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "master_list.xlsx")
    
    master_file = st.file_uploader("Upload custom register (.xlsx)", type=["xlsx"])
    master_df = None
    
    if master_file:
        with tempfile.NamedTemporaryFile(delete=False, suffix=".xlsx") as tmp:
            tmp.write(master_file.read())
            master_path = tmp.name
        
        try:
            master_df = load_master_list(master_path)
            st.success("Custom QMS database loaded.")
        except Exception as e:
            st.error(
                "❌ **Failed to load custom master list:**\n\n"
                f"{e}\n\n"
                "**Please ensure your file:**\n"
                "- Has a worksheet named `'Master List'`.\n"
                "- Contains required columns: `Template_ID`, `Template_Name`, `Category`, `Latest_Version`, `Status`, `Effective_Date`, `Superseded_By`, `Owner_Department`."
            )
            st.info("Reverting to default Alcon mock registry.")
            master_df = None

    if master_df is None:
        master_path = default_path
        try:
            master_df = load_master_list(master_path)
            st.info("Using default Alcon mock registry.")
        except PermissionError:
            st.error(
                "⚠️ **Failed to load default master list: File is Locked**\n\n"
                "The default Excel registry file is currently open in another program (like Microsoft Excel):\n\n"
                f"`{master_path}`\n\n"
                "**How to fix:**\n"
                "1. Close the file in Microsoft Excel or any other spreadsheet application.\n"
                "2. Refresh this page to retry loading the QMS database."
            )
            st.stop()
        except Exception as e:
            # Rebuild default if missing/corrupt
            try:
                st.warning("Default master list not found or corrupted. Rebuilding default registry...")
                import subprocess
                build_script = os.path.join(os.path.dirname(os.path.abspath(__file__)), "build_master_list.py")
                subprocess.run([sys.executable, build_script], check=True)
                master_df = load_master_list(master_path)
                st.success("Rebuilt and loaded default master list.")
            except Exception as rebuild_err:
                st.error(f"Critical Error: Failed to load or rebuild default master list: {rebuild_err}")
                st.stop()

    # Registry Stats Widget
    total_templates = len(master_df)
    effective_count = len(master_df[master_df["Status"] == "Effective"])
    superseded_count = len(master_df[master_df["Status"] == "Superseded"])
    withdrawn_count = len(master_df[master_df["Status"] == "Withdrawn"])

    st.markdown(
        f"""
        <div style="background-color: #1F2937; border-radius: 8px; padding: 12px; border: 1px solid #374151; font-size: 13px;">
            <div style="font-weight: 700; color: #9CA3AF; margin-bottom: 8px;">DATABASE SUMMARY</div>
            <table style="width: 100%; color: #D1D5DB;">
                <tr><td>Total Registered:</td><td style="text-align:right; font-weight:700;">{total_templates}</td></tr>
                <tr><td><span style="color:#10B981;">●</span> Effective:</td><td style="text-align:right; font-weight:700; color:#10B981;">{effective_count}</td></tr>
                <tr><td><span style="color:#F59E0B;">●</span> Superseded:</td><td style="text-align:right; font-weight:700; color:#F59E0B;">{superseded_count}</td></tr>
                <tr><td><span style="color:#EF4444;">●</span> Withdrawn:</td><td style="text-align:right; font-weight:700; color:#EF4444;">{withdrawn_count}</td></tr>
            </table>
        </div>
        """,
        unsafe_allow_html=True
    )

    # Manual search widget
    st.markdown("---")
    st.markdown("### 🔍 Registry Lookup")
    search_id = st.text_input("Look up QMS Template ID directly:", placeholder="e.g. V-QMS-0114221").strip().upper()
    if search_id:
        if search_id in master_df.index:
            row = master_df.loc[search_id]
            st.markdown(
                f"""
                <div class="search-row">
                    <strong style="color: #60A5FA;">{row['Template_Name']}</strong><br>
                    <small>Category: {row['Category']}</small><br>
                    <small>Owner: {row['Owner_Department']}</small><br>
                    <small>Latest Version: <strong>v{row['Latest_Version']}</strong></small><br>
                    <small>Status: <span class="badge badge-{row['Status'].lower()}">{row['Status']}</span></small>
                    {f"<br><small style='color: #F87171;'>Replaced By: {row['Superseded_By']}</small>" if row['Superseded_By'] else ""}
                </div>
                """,
                unsafe_allow_html=True
            )
        else:
            st.warning("Template ID not found in registry.")

# Main Screen Tabs
tab1, tab2, tab3 = st.tabs([
    "📂 Single File Verification", 
    "🗂️ Batch Processing System", 
    "🛡️ Compliance Architecture"
])

# Tab 1: Single Verification
with tab1:
    st.markdown("### 📑 Check Document Stamping")
    uploaded = st.file_uploader("Upload a controlled document to audit (.docx or .pdf):", type=["docx", "pdf"], key="single_uploader")

    if uploaded:
        suffix = os.path.splitext(uploaded.name)[1]
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            tmp.write(uploaded.read())
            doc_path = tmp.name

        with st.spinner("Analyzing document headers and section footers..."):
            extraction = extract(doc_path)
            
            if extraction["error"]:
                result = {
                    "verdict": "FLAG",
                    "message": f"Extraction failure: {extraction['error']}",
                    "matched_row": None
                }
            else:
                result = check(extraction["template_id"], extraction["version"], master_df)

        # Alert presentation
        icon, alert_class = {
            "PASS": ("✅", "alert-pass"),
            "WARN": ("⚠️", "alert-warn"),
            "FAIL": ("❌", "alert-fail"),
            "FLAG": ("❓", "alert-flag")
        }[result["verdict"]]

        st.markdown(
            f"""
            <div class="custom-alert {alert_class}">
                <h3 style="margin: 0; color: inherit !important; font-size: 20px;">{icon} VERDICT: {result['verdict']}</h3>
                <p style="margin: 8px 0 0 0; font-size: 15px; font-weight: 500; line-height: 1.5;">{result['message']}</p>
            </div>
            """,
            unsafe_allow_html=True
        )

        # Side-by-side metric display
        c1, c2, c3, c4 = st.columns(4)
        
        c1.markdown(
            f"""
            <div class="metric-card">
                <h4>Extracted ID</h4>
                <p style="color: #60A5FA;">{extraction['template_id'] or 'Not Found'}</p>
            </div>
            """,
            unsafe_allow_html=True
        )
        
        c2.markdown(
            f"""
            <div class="metric-card">
                <h4>Document Version</h4>
                <p>{extraction['version'] or 'Not Found'}</p>
            </div>
            """,
            unsafe_allow_html=True
        )

        # Query registry details
        status_text = "Not Found"
        latest_text = "N/A"
        if result.get("matched_row"):
            status_text = result["matched_row"]["Status"]
            latest_text = f"v{result['matched_row']['Latest_Version']}"
        
        # Color status
        status_color = "#9CA3AF"
        if status_text == "Effective":
            status_color = "#10B981"
        elif status_text == "Superseded":
            status_color = "#F59E0B"
        elif status_text == "Withdrawn":
            status_color = "#EF4444"

        c3.markdown(
            f"""
            <div class="metric-card">
                <h4>Registry Status</h4>
                <p style="color: {status_color};">{status_text}</p>
            </div>
            """,
            unsafe_allow_html=True
        )
        
        c4.markdown(
            f"""
            <div class="metric-card">
                <h4>Registry Latest</h4>
                <p>{latest_text}</p>
            </div>
            """,
            unsafe_allow_html=True
        )

        # Audit information expanders
        with st.expander("🔍 Extraction details (Raw Text Captured from Footer)"):
            st.write(f"**Target File:** `{uploaded.name}`")
            st.write(f"**Extracted Template ID:** `{extraction['template_id']}`")
            st.write(f"**Extracted Version:** `{extraction['version']}`")
            st.text_area("Footer extraction buffer:", value=extraction['raw_footer'] or "[No text layer found in page footers]", height=150)

        if result.get("matched_row"):
            with st.expander("📋 Matched QMS Registry Details"):
                st.json(result["matched_row"])

        # Cleanup file
        os.unlink(doc_path)
    else:
        # Pre-upload instructions
        st.markdown(
            """
            <div style="background-color: #1F2937; border-radius: 8px; border: 1px solid #374151; padding: 25px; text-align: center; color: #9CA3AF; margin-top: 15px;">
                <div style="font-size: 40px; margin-bottom: 12px; opacity: 0.8;">📤</div>
                <strong>Drag and drop your .docx or .pdf file here</strong><br>
                The analyzer will extract the template stamped inside the footer boundaries (bottom 12% margin) and look it up in the registry.
            </div>
            """,
            unsafe_allow_html=True
        )

# Tab 2: Batch Verification
with tab2:
    st.markdown("### 🗂️ High-Throughput Batch Audit")
    st.caption("Verify template compliance for multiple engineering documents simultaneously.")
    
    batch_uploaded = st.file_uploader("Upload files to batch verify (.docx or .pdf):", type=["docx", "pdf"], accept_multiple_files=True, key="batch_uploader")

    if batch_uploaded:
        st.markdown("---")
        results = []
        
        progress_text = "Processing document batch. Please wait..."
        progress_bar = st.progress(0.0, text=progress_text)
        
        for idx, file in enumerate(batch_uploaded):
            suffix = os.path.splitext(file.name)[1]
            with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
                tmp.write(file.read())
                doc_path = tmp.name
            
            # Extract and check
            extraction = extract(doc_path)
            if extraction["error"]:
                res = {"verdict": "FLAG", "message": f"Extraction error: {extraction['error']}", "matched_row": None}
            else:
                res = check(extraction["template_id"], extraction["version"], master_df)
            
            # Format report row
            results.append({
                "Filename": file.name,
                "Template_ID": extraction["template_id"] or "Not Found",
                "Extracted_Version": extraction["version"] or "Not Found",
                "Verdict": res["verdict"],
                "Details": res["message"]
            })
            
            # Update progress
            progress_bar.progress((idx + 1) / len(batch_uploaded), text=f"Audited {idx+1} of {len(batch_uploaded)} files...")
            os.unlink(doc_path)
        
        progress_bar.empty()
        
        # Build beautifully styled table
        table_rows = ""
        for r in results:
            badge_class = f"badge badge-{r['Verdict'].lower()}"
            table_rows += f"""<tr>
<td style="font-weight: 600;">{r['Filename']}</td>
<td style="color: #60A5FA; font-family: monospace;">{r['Template_ID']}</td>
<td style="text-align: center;">{r['Extracted_Version']}</td>
<td style="text-align: center;"><span class="{badge_class}">{r['Verdict']}</span></td>
<td style="color: #9CA3AF; max-width: 400px; font-size:13px;">{r['Details']}</td>
</tr>"""
        
        st.markdown(
            f"""<table class="custom-table">
<thead>
<tr>
<th>File audited</th>
<th>Template ID</th>
<th style="text-align: center;">Version</th>
<th style="text-align: center;">Verdict</th>
<th>Status details & Action guidance</th>
</tr>
</thead>
<tbody>
{table_rows}
</tbody>
</table>""",
            unsafe_allow_html=True
        )

        # Generate download report
        df_report = pd.DataFrame(results)
        csv = df_report.to_csv(index=False).encode('utf-8')
        st.download_button(
            label="📥 Download Validation Report (CSV)",
            data=csv,
            file_name="qms_compliance_audit_report.csv",
            mime="text/csv",
        )
    else:
        st.markdown(
            """
            <div style="background-color: #1F2937; border-radius: 8px; border: 1px solid #374151; padding: 25px; text-align: center; color: #9CA3AF; margin-top: 15px;">
                <div style="font-size: 40px; margin-bottom: 12px; opacity: 0.8;">🗂️</div>
                <strong>Drag and drop multiple .docx or .pdf files here</strong><br>
                Get an instant audit overview, side-by-side compliance comparisons, and download a validated audit trail.
            </div>
            """,
            unsafe_allow_html=True
        )

# Tab 3: System Logic
with tab3:
    st.markdown("### 🛡️ Compliance Audit Logic Tree")
    st.caption("How Alcon QMS automatically computes verdicts and matches data fields.")

    st.markdown(
        """
        <div class="custom-alert alert-flag" style="border-left: 0; background-color: #111827; border: 1px solid #1E293B;">
            <strong>FDA 21 CFR Part 11 Audit Trail & Verification Model:</strong><br>
            To meet regulatory safety guidelines, the Outdated Template Detector operates as a <strong>deterministic verification service</strong>. 
            Unlike probabilistic AI models that can exhibit hallucination, this tool employs precise regular expression boundaries and exact database key lookups. This ensures a fully reproducible audit trail that validation teams can trust.
        </div>
        """,
        unsafe_allow_html=True
    )

    col_tree_1, col_tree_2 = st.columns(2)
    
    with col_tree_1:
        st.markdown(
            """
            <div class="step-card">
                <strong><span class="step-number">01</span> Footer Text Extraction</strong><br>
                <div style="font-size: 13px; color: #9CA3AF; margin-top: 5px;">
                    Reads footers including section footers (page boundaries, tables, paragraphs) in <code>.docx</code> or bottom 12% bounds of <code>.pdf</code>.
                </div>
            </div>
            <div class="step-card">
                <strong><span class="step-number">02</span> Regular Expression Parsing</strong><br>
                <div style="font-size: 13px; color: #9CA3AF; margin-top: 5px;">
                    Searches for Template ID token patterns matching <code>V-QMS-\\d{7}</code> and parses numeric versions preceding keywords like <code>Version</code> or <code>Revision</code>.
                </div>
            </div>
            <div class="step-card">
                <strong><span class="step-number">03</span> Registry Matching</strong><br>
                <div style="font-size: 13px; color: #9CA3AF; margin-top: 5px;">
                    Looks up normalized Template ID in the QMS master list database index.
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

    with col_tree_2:
        st.markdown(
            """
            <div class="step-card">
                <strong><span class="step-number">04</span> Status Verification</strong><br>
                <div style="font-size: 13px; color: #9CA3AF; margin-top: 5px;">
                    Checks template status. If status is <code>Withdrawn</code> or <code>Superseded</code>, returns a <strong>FAIL</strong> verdict with guidance on direct replacement targets.
                </div>
            </div>
            <div class="step-card">
                <strong><span class="step-number">05</span> Currency Check</strong><br>
                <div style="font-size: 13px; color: #9CA3AF; margin-top: 5px;">
                    Compares extracted document version with the registry's <code>Latest_Version</code>. If version matches, returns <strong>PASS</strong>. If older, returns <strong>WARN</strong>.
                </div>
            </div>
            <div class="step-card">
                <strong><span class="step-number">06</span> OCR Fallback</strong><br>
                <div style="font-size: 13px; color: #9CA3AF; margin-top: 5px;">
                    Scanned image-only PDFs with no text layer automatically engage OCR fallback to extract rasterized visual stamps from page margins.
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

# Footer Divider
st.divider()
st.markdown(
    """
    <div style="text-align: center; font-size: 11px; color: #4B5563;">
        Alcon QMS Outdated Template Detector v2.0.0 • Developed for Alcon Quality Assurance & Document Control Standards.
    </div>
    """,
    unsafe_allow_html=True
)
