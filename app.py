import streamlit as st
import pandas as pd
import io
from datetime import datetime

st.set_page_config(
    page_title="Kylas CRM Merger",
    page_icon="🔗",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS ──────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@300;400;500;600&family=DM+Mono:wght@400;500&display=swap');

html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }

.stApp { background: #0f1117; }

/* Sidebar */
[data-testid="stSidebar"] {
    background: #161b27;
    border-right: 1px solid #1e2535;
}

/* Cards */
.metric-card {
    background: linear-gradient(135deg, #1a2035 0%, #1e2840 100%);
    border: 1px solid #2a3550;
    border-radius: 12px;
    padding: 20px 24px;
    margin-bottom: 12px;
}
.metric-card .label {
    color: #6b7fa3;
    font-size: 12px;
    font-weight: 500;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    margin-bottom: 6px;
}
.metric-card .value {
    color: #e8edf5;
    font-size: 28px;
    font-weight: 600;
    font-family: 'DM Mono', monospace;
    line-height: 1;
}
.metric-card .sub {
    color: #4CAF50;
    font-size: 12px;
    margin-top: 6px;
}

/* Upload zone */
.upload-box {
    background: #161b27;
    border: 2px dashed #2a3550;
    border-radius: 12px;
    padding: 20px;
    margin-bottom: 16px;
    transition: border-color 0.2s;
}
.upload-label {
    font-size: 13px;
    font-weight: 600;
    color: #6b7fa3;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    margin-bottom: 8px;
}
.upload-tag {
    display: inline-block;
    background: #1e2840;
    border: 1px solid #2a3550;
    border-radius: 6px;
    padding: 3px 10px;
    font-size: 11px;
    font-family: 'DM Mono', monospace;
    color: #7c93c3;
    margin-bottom: 10px;
}

/* Section headers */
.section-header {
    font-size: 11px;
    font-weight: 600;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    color: #4a5a7a;
    margin: 24px 0 12px;
    padding-bottom: 8px;
    border-bottom: 1px solid #1e2535;
}

/* Status badge */
.badge-ok   { background:#0d3320; color:#4CAF50; border:1px solid #1a5c35; border-radius:20px; padding:3px 12px; font-size:12px; font-weight:600; display:inline-block; }
.badge-warn { background:#332200; color:#FFA726; border:1px solid #5c3a00; border-radius:20px; padding:3px 12px; font-size:12px; font-weight:600; display:inline-block; }
.badge-err  { background:#330d0d; color:#EF5350; border:1px solid #5c1a1a; border-radius:20px; padding:3px 12px; font-size:12px; font-weight:600; display:inline-block; }

/* Title */
.app-title  { font-size:28px; font-weight:700; color:#e8edf5; letter-spacing:-0.02em; }
.app-sub    { font-size:14px; color:#4a5a7a; margin-top:4px; }

/* Column color bands in preview */
.col-deal    { color: #7c93c3; }
.col-contact { color: #66bb6a; }
.col-notes   { color: #42a5f5; }

/* Download button */
.stDownloadButton > button {
    background: linear-gradient(135deg, #1a5c96 0%, #1565c0 100%) !important;
    color: white !important;
    border: none !important;
    border-radius: 8px !important;
    font-weight: 600 !important;
    font-family: 'DM Sans', sans-serif !important;
    padding: 10px 24px !important;
    width: 100% !important;
    font-size: 14px !important;
    letter-spacing: 0.02em !important;
}

/* Primary button */
.stButton > button {
    background: linear-gradient(135deg, #1a5c96 0%, #1565c0 100%) !important;
    color: white !important;
    border: none !important;
    border-radius: 8px !important;
    font-weight: 600 !important;
    font-family: 'DM Sans', sans-serif !important;
    padding: 10px 24px !important;
    width: 100% !important;
    font-size: 14px !important;
}

/* Dataframe */
[data-testid="stDataFrame"] {
    border: 1px solid #1e2535 !important;
    border-radius: 10px !important;
    overflow: hidden !important;
}

/* Remove default padding */
.block-container { padding-top: 2rem; padding-bottom: 2rem; }

div[data-testid="stFileUploader"] label { display: none; }
</style>
""", unsafe_allow_html=True)


# ── Helpers ─────────────────────────────────────────────────────────────────

def join_vals(series, sep=" | "):
    vals = [str(v) for v in series if v is not None and str(v).strip() not in ("", "nan", "NaN", "None")]
    return sep.join(vals) if vals else ""


def merge_files(deals_df, contacts_df, notes_df):
    deals_df["ID"] = deals_df["ID"].astype(str).str.strip()
    contacts_df["Associated Entity Id"] = contacts_df["Associated Entity Id"].astype(str).str.strip()
    notes_df["Associated entity id"] = notes_df["Associated entity id"].astype(str).str.strip()

    contacts_df["Full_Name"] = (
        contacts_df["First Name"].fillna("").astype(str) + " " +
        contacts_df["Last Name"].fillna("").astype(str)
    ).str.strip()

    # Aggregate contacts
    c_agg = {}
    for deal_id, grp in contacts_df.groupby("Associated Entity Id"):
        c_agg[deal_id] = {
            "Contact_Name":   join_vals(grp["Full_Name"]),
            "Phone_Numbers":  join_vals(grp["Phone Numbers"]) if "Phone Numbers" in grp.columns else "",
            "Emails":         join_vals(grp["Emails"]) if "Emails" in grp.columns else "",
            "Contact_Owner":  join_vals(grp["Owner"].unique()),
        }
    contacts_agg = pd.DataFrame.from_dict(c_agg, orient="index").reset_index()
    contacts_agg.rename(columns={"index": "ID"}, inplace=True)

    # Aggregate notes
    n_agg = {}
    for deal_id, grp in notes_df.groupby("Associated entity id"):
        n_agg[deal_id] = {
            "Notes_Count":   len(grp),
            "Notes_Content": " || ".join([str(v) for v in grp["Content"] if str(v) not in ("", "nan", "NaN")]),
            "Last_Note_Date": grp["Created At"].max() if "Created At" in grp.columns else "",
        }
    notes_agg = pd.DataFrame.from_dict(n_agg, orient="index").reset_index()
    notes_agg.rename(columns={"index": "ID"}, inplace=True)

    merged = deals_df.merge(contacts_agg, on="ID", how="left").merge(notes_agg, on="ID", how="left")

    # Reorder columns
    core = ["ID", "Name", "Pipeline", "Pipeline Stage", "Owner",
            "Actual Value", "Actual Value Currency", "Estimated Value", "Estimated Value Currency",
            "Source", "Campaign"]
    contact_cols = ["Contact_Name", "Phone_Numbers", "Emails", "Contact_Owner"]
    notes_cols   = ["Notes_Count", "Notes_Content", "Last_Note_Date"]
    existing_core    = [c for c in core        if c in merged.columns]
    existing_contact = [c for c in contact_cols if c in merged.columns]
    existing_notes   = [c for c in notes_cols   if c in merged.columns]
    remaining = [c for c in merged.columns if c not in existing_core + existing_contact + existing_notes]
    merged = merged[existing_core + existing_contact + existing_notes + remaining]

    return merged, existing_contact, existing_notes


def to_excel_bytes(df):
    from openpyxl import load_workbook
    from openpyxl.styles import Font, PatternFill, Alignment
    from openpyxl.utils import get_column_letter

    buf = io.BytesIO()
    df.to_excel(buf, index=False)
    buf.seek(0)
    wb = load_workbook(buf)
    ws = wb.active
    ws.title = "CRM Merged"

    header_fill   = PatternFill("solid", start_color="1F3864", end_color="1F3864")
    contact_fill_h = PatternFill("solid", start_color="375623", end_color="375623")
    notes_fill_h  = PatternFill("solid", start_color="1F5C8B", end_color="1F5C8B")
    contact_fill  = PatternFill("solid", start_color="E2EFDA", end_color="E2EFDA")
    notes_fill    = PatternFill("solid", start_color="DEEAF1", end_color="DEEAF1")
    hfont  = Font(bold=True, color="FFFFFF", name="Arial", size=10)
    dfont  = Font(name="Arial", size=9)
    center = Alignment(horizontal="center", vertical="center", wrap_text=True)
    left   = Alignment(horizontal="left",   vertical="center", wrap_text=True)

    cols = list(df.columns)
    contact_idxs = {cols.index(c)+1 for c in ["Contact_Name","Phone_Numbers","Emails","Contact_Owner"] if c in cols}
    notes_idxs   = {cols.index(c)+1 for c in ["Notes_Count","Notes_Content","Last_Note_Date"] if c in cols}

    col_widths = {
        "ID":14,"Name":26,"Pipeline":18,"Pipeline Stage":20,"Owner":18,
        "Actual Value":14,"Actual Value Currency":10,"Estimated Value":14,"Estimated Value Currency":10,
        "Source":15,"Campaign":20,"Contact_Name":26,"Phone_Numbers":26,"Emails":32,
        "Contact_Owner":18,"Notes_Count":10,"Notes_Content":42,"Last_Note_Date":18,
    }

    for i, cell in enumerate(ws[1], 1):
        cell.font = hfont
        cell.alignment = center
        if i in contact_idxs:
            cell.fill = contact_fill_h
        elif i in notes_idxs:
            cell.fill = notes_fill_h
        else:
            cell.fill = header_fill
        ws.column_dimensions[get_column_letter(i)].width = col_widths.get(cols[i-1], 15)

    for row in ws.iter_rows(min_row=2):
        for cell in row:
            cell.font = dfont
            cell.alignment = left
            if cell.column in contact_idxs:
                cell.fill = contact_fill
            elif cell.column in notes_idxs:
                cell.fill = notes_fill

    ws.freeze_panes = "A2"
    ws.row_dimensions[1].height = 30

    out = io.BytesIO()
    wb.save(out)
    out.seek(0)
    return out.read()


# ── Sidebar ──────────────────────────────────────────────────────────────────

with st.sidebar:
    st.markdown('<div class="app-title">🔗 CRM Merger</div>', unsafe_allow_html=True)
    st.markdown('<div class="app-sub">Kylas Export Consolidator</div>', unsafe_allow_html=True)
    st.markdown("---")

    st.markdown('<div class="section-header">Upload Export Files</div>', unsafe_allow_html=True)

    st.markdown('<div class="upload-label">📋 Deals Export</div><div class="upload-tag">Kylas_Deal_data_export_*.csv</div>', unsafe_allow_html=True)
    deals_file = st.file_uploader("Deals", type=["csv"], key="deals", label_visibility="collapsed")

    st.markdown('<div class="upload-label">👤 Contacts Export</div><div class="upload-tag">Kylas_Contact_data_export_*.csv</div>', unsafe_allow_html=True)
    contacts_file = st.file_uploader("Contacts", type=["csv"], key="contacts", label_visibility="collapsed")

    st.markdown('<div class="upload-label">📝 Notes Export</div><div class="upload-tag">Kylas_note_data_export_*.csv</div>', unsafe_allow_html=True)
    notes_file = st.file_uploader("Notes", type=["csv"], key="notes", label_visibility="collapsed")

    st.markdown("---")

    # File status
    files = {"Deals": deals_file, "Contacts": contacts_file, "Notes": notes_file}
    for label, f in files.items():
        if f:
            st.markdown(f'<span class="badge-ok">✓ {label}</span>', unsafe_allow_html=True)
        else:
            st.markdown(f'<span class="badge-warn">○ {label} — not uploaded</span>', unsafe_allow_html=True)

    all_ready = all(files.values())
    st.markdown("<br>", unsafe_allow_html=True)
    merge_clicked = st.button("⚡ Merge & Export", disabled=not all_ready)


# ── Main Area ─────────────────────────────────────────────────────────────────

if not any(files.values()):
    st.markdown("""
    <div style='text-align:center; padding: 80px 40px;'>
        <div style='font-size:56px; margin-bottom:20px;'>🔗</div>
        <div style='font-size:24px; font-weight:700; color:#e8edf5; margin-bottom:12px;'>Kylas CRM Merger</div>
        <div style='font-size:15px; color:#4a5a7a; max-width:480px; margin:0 auto; line-height:1.7;'>
            Upload your three Kylas export files from the sidebar —
            <b style='color:#7c93c3'>Deals</b>, <b style='color:#66bb6a'>Contacts</b>, and <b style='color:#42a5f5'>Notes</b> —
            and get a single consolidated Excel file in seconds.
        </div>
        <div style='margin-top:40px; display:flex; justify-content:center; gap:16px; flex-wrap:wrap;'>
            <div style='background:#161b27; border:1px solid #1e2535; border-radius:10px; padding:16px 24px; font-size:13px; color:#6b7fa3;'>📋 Deals CSV</div>
            <div style='color:#2a3550; font-size:24px; line-height:52px;'>+</div>
            <div style='background:#161b27; border:1px solid #1e2535; border-radius:10px; padding:16px 24px; font-size:13px; color:#6b7fa3;'>👤 Contacts CSV</div>
            <div style='color:#2a3550; font-size:24px; line-height:52px;'>+</div>
            <div style='background:#161b27; border:1px solid #1e2535; border-radius:10px; padding:16px 24px; font-size:13px; color:#6b7fa3;'>📝 Notes CSV</div>
            <div style='color:#2a3550; font-size:24px; line-height:52px;'>→</div>
            <div style='background:linear-gradient(135deg,#1a2035,#1e2840); border:1px solid #2a3550; border-radius:10px; padding:16px 24px; font-size:13px; color:#e8edf5; font-weight:600;'>✨ Merged Excel</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

elif not all_ready:
    missing = [k for k, v in files.items() if not v]
    st.warning(f"⚠️ Still waiting for: **{', '.join(missing)}**")

if all_ready and merge_clicked:
    with st.spinner("Merging your CRM data..."):
        try:
            deals_df    = pd.read_csv(deals_file)
            contacts_df = pd.read_csv(contacts_file)
            notes_df    = pd.read_csv(notes_file)

            merged, contact_cols, notes_cols = merge_files(deals_df, contacts_df, notes_df)
            st.session_state["merged"] = merged
            st.session_state["contact_cols"] = contact_cols
            st.session_state["notes_cols"] = notes_cols
            st.success("✅ Merge complete!")
        except Exception as e:
            st.error(f"❌ Error during merge: {e}")

if "merged" in st.session_state:
    merged = st.session_state["merged"]
    contact_cols = st.session_state.get("contact_cols", [])
    notes_cols   = st.session_state.get("notes_cols", [])

    # Metrics row
    total_deals    = len(merged)
    matched_contact = merged["Contact_Name"].notna().sum() if "Contact_Name" in merged.columns else 0
    matched_notes   = merged["Notes_Count"].notna().sum() if "Notes_Count" in merged.columns else 0
    total_notes_count = int(merged["Notes_Count"].sum()) if "Notes_Count" in merged.columns else 0

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(f"""
        <div class="metric-card">
            <div class="label">Total Deals</div>
            <div class="value">{total_deals:,}</div>
            <div class="sub">rows in merged sheet</div>
        </div>""", unsafe_allow_html=True)
    with c2:
        pct = int(matched_contact / total_deals * 100) if total_deals else 0
        st.markdown(f"""
        <div class="metric-card">
            <div class="label">Deals with Contact</div>
            <div class="value">{matched_contact:,}</div>
            <div class="sub">{pct}% matched</div>
        </div>""", unsafe_allow_html=True)
    with c3:
        pct2 = int(matched_notes / total_deals * 100) if total_deals else 0
        st.markdown(f"""
        <div class="metric-card">
            <div class="label">Deals with Notes</div>
            <div class="value">{matched_notes:,}</div>
            <div class="sub">{pct2}% matched</div>
        </div>""", unsafe_allow_html=True)
    with c4:
        st.markdown(f"""
        <div class="metric-card">
            <div class="label">Total Notes</div>
            <div class="value">{total_notes_count:,}</div>
            <div class="sub">across all deals</div>
        </div>""", unsafe_allow_html=True)

    # Filters
    st.markdown('<div class="section-header">Filter & Search</div>', unsafe_allow_html=True)
    f1, f2, f3 = st.columns([2, 2, 2])
    with f1:
        search = st.text_input("🔍 Search by name / contact / phone", placeholder="Type to filter...")
    with f2:
        pipelines = ["All"] + sorted(merged["Pipeline"].dropna().unique().tolist()) if "Pipeline" in merged.columns else ["All"]
        pipeline_filter = st.selectbox("Pipeline", pipelines)
    with f3:
        stages = ["All"] + sorted(merged["Pipeline Stage"].dropna().unique().tolist()) if "Pipeline Stage" in merged.columns else ["All"]
        stage_filter = st.selectbox("Pipeline Stage", stages)

    display = merged.copy()
    if search:
        mask = pd.Series(False, index=display.index)
        for col in ["Name", "Contact_Name", "Phone_Numbers", "Emails"]:
            if col in display.columns:
                mask |= display[col].astype(str).str.contains(search, case=False, na=False)
        display = display[mask]
    if pipeline_filter != "All" and "Pipeline" in display.columns:
        display = display[display["Pipeline"] == pipeline_filter]
    if stage_filter != "All" and "Pipeline Stage" in display.columns:
        display = display[display["Pipeline Stage"] == stage_filter]

    st.markdown(f'<div class="section-header">Preview — {len(display):,} rows</div>', unsafe_allow_html=True)

    # Show only key columns in preview
    preview_cols = ["ID","Name","Pipeline","Pipeline Stage","Owner","Actual Value"] + contact_cols[:3] + notes_cols[:2]
    preview_cols = [c for c in preview_cols if c in display.columns]
    st.dataframe(display[preview_cols].head(200), use_container_width=True, height=380)

    if len(display) > 200:
        st.caption(f"Showing first 200 of {len(display):,} rows. Download to see all.")

    # Download
    st.markdown('<div class="section-header">Export</div>', unsafe_allow_html=True)
    d1, d2 = st.columns(2)
    with d1:
        fname = f"CRM_Merged_{datetime.now().strftime('%Y%m%d_%H%M')}.xlsx"
        excel_bytes = to_excel_bytes(display)
        st.download_button(
            label="⬇️ Download Excel (.xlsx)",
            data=excel_bytes,
            file_name=fname,
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )
    with d2:
        csv_bytes = display.to_csv(index=False).encode("utf-8")
        fname_csv = f"CRM_Merged_{datetime.now().strftime('%Y%m%d_%H%M')}.csv"
        st.download_button(
            label="⬇️ Download CSV",
            data=csv_bytes,
            file_name=fname_csv,
            mime="text/csv",
        )
