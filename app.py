from pathlib import Path
import streamlit as st
import pandas as pd

from modules.pdf_report import generate_pdf_report
from modules.priority_engine import analyze_call
from modules.duplicate_detection import check_duplicate

from database.db import (
    create_table,
    save_emergency,
    get_emergencies,
    update_emergency_status,
    save_review_details,
    get_audit_logs
)

from modules.authentication import (
    create_auth_table,
    users_exist,
    create_initial_accounts,
    authenticate_user
)

from modules.access_control import (
    get_menu_options,
    is_authenticated,
    has_permission
)


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="CrisisCall AI",
    page_icon="🚨",
    layout="wide"
)
# --------------------------------------------------
# LOAD PROFESSIONAL CSS THEME
# --------------------------------------------------

def load_css():
    css_path = Path(__file__).parent / "styles" / "custom.css"

    if css_path.exists():
        with open(css_path, encoding="utf-8") as css_file:
            st.markdown(
                f"<style>{css_file.read()}</style>",
                unsafe_allow_html=True
            )
    else:
        st.warning("Custom CSS file not found.")

load_css()

create_table()
create_auth_table()


# --------------------------------------------------
# FIRST-TIME SETUP AND LOGIN
# --------------------------------------------------

if "user" not in st.session_state:
    st.session_state["user"] = None

if not users_exist():

    st.title("🚨 CrisisCall AI")
    st.subheader("Initial Account Setup")

    st.info("Create your first Admin and Reviewer accounts.")

    with st.form("initial_setup_form"):

        st.markdown("### Admin Account")

        admin_username = st.text_input("Admin Username")

        admin_password = st.text_input(
            "Admin Password (minimum 10 characters)",
            type="password"
        )

        st.markdown("### Reviewer Account")

        reviewer_username = st.text_input("Reviewer Username")

        reviewer_password = st.text_input(
            "Reviewer Password (minimum 10 characters)",
            type="password"
        )

        setup_button = st.form_submit_button("Create Accounts")

    if setup_button:

        try:

            create_initial_accounts(
                admin_username,
                admin_password,
                reviewer_username,
                reviewer_password
            )

            st.success("Accounts created successfully! Please log in.")
            st.rerun()

        except ValueError as error:
            st.error(str(error))

        except Exception:
            st.error("Account setup failed. Please try again.")

    st.stop()



# --------------------------------------------------
# LOGIN
# --------------------------------------------------

if st.session_state["user"] is None:

    # LOGIN PAGE STYLING
    st.markdown(
        """
        <style>
        .login-container {
            max-width: 650px;
            margin: 35px auto 10px auto;
            padding: 35px;
            background: #ffffff;
            border: 1px solid #e2e8f0;
            border-radius: 20px;
            box-shadow: 0 8px 30px rgba(16,36,58,0.08);
            text-align: center;
        }

        .login-brand {
            color: #20bfa9;
            font-size: 13px;
            font-weight: 800;
            letter-spacing: 3px;
        }

        .login-heading {
            color: #10243a;
            font-size: 32px;
            font-weight: 800;
            margin: 12px 0;
        }

        .login-description {
            color: #718096;
            font-size: 15px;
            line-height: 1.6;
        }

        .login-security {
            color: #718096;
            font-size: 12px;
            text-align: center;
            margin-top: 18px;
        }
        </style>

        <div class="login-container">
            <div class="login-brand">
                CRISISCALL AI
            </div>
            <div class="login-heading">
                Emergency Intelligence Platform
            </div>
            <div class="login-description">
                Secure access to the intelligent emergency
                call analysis and incident management system.
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    # LOGIN FORM
    st.markdown("### Secure Account Login")

    with st.form("login_form"):

        username = st.text_input(
            "Username",
            placeholder="Enter your username"
        )

        password = st.text_input(
            "Password",
            type="password",
            placeholder="Enter your password"
        )

        login_button = st.form_submit_button(
            "Login to CrisisCall AI",
            type="primary",
            use_container_width=True
        )

    if login_button:

        if not username.strip() or not password:

            st.error("Please enter both username and password.")

        else:

            user = authenticate_user(username, password)

            if user:

                st.session_state["user"] = user

                st.success("Login successful!")
                st.rerun()

            else:

                st.error("Invalid username or password.")

    st.markdown(
        """
        <div class="login-security">
            <p>SECURE ACCESS | AUTHORIZED USERS ONLY</p>
            <p>CrisisCall AI — Educational Prototype</p>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.stop()


# --------------------------------------------------
# SESSION AUTHENTICATION VALIDATION
# --------------------------------------------------

current_user = st.session_state.get("user")

if not is_authenticated(current_user):

    st.session_state.clear()

    st.error("Invalid session. Please log in again.")

    st.rerun()


# --------------------------------------------------
# LOGGED-IN USER
# --------------------------------------------------

st.sidebar.markdown(
    """
    <div style="
        background:linear-gradient(135deg,#183b52,#10243a);
        padding:18px;
        border-radius:12px;
        margin-bottom:15px;
    ">
        <div style="color:#20bfa9;font-size:12px;
                    font-weight:800;letter-spacing:2px;">
            CRISISCALL AI
        </div>
        <div style="color:white;font-size:18px;
                    font-weight:700;margin-top:7px;">
            Operations Portal
        </div>
        <div style="color:#d3e1eb;font-size:12px;">
            Emergency Intelligence System
        </div>
    </div>
    """,
    unsafe_allow_html=True
)

st.sidebar.success(
    f"Logged in: {current_user['username']} "
    f"({current_user['role']})"
)

if st.sidebar.button("Logout", use_container_width=True):

    st.session_state.clear()
    st.rerun()


# APPLICATION HEADER

st.title("CrisisCall AI")

st.subheader(
    "Intelligent Emergency Call Analysis System"
)

st.warning(
    "Educational prototype only. AI results are experimental. "
    "All emergency assessments require trained human review. "
    "This application does not dispatch emergency services."
)



# --------------------------------------------------
# PROFESSIONAL ROLE-BASED SIDEBAR NAVIGATION
# --------------------------------------------------

menu_options = get_menu_options(current_user["role"])

# Navigation icons
menu_icons = {
    "Dashboard": "🏠",
    "Analyze Emergency Call": "🚨",
    "Incident Records": "📋",
    "Manage Incident Status": "⚙️",
    "Human Review & Verification": "🛡️",
    "Analytics": "📊",
    "Audit Logs": "🔐"
}

st.sidebar.markdown(
    """
    <div style="
        padding:10px 0 15px 0;
        border-bottom:1px solid #365064;
        margin-bottom:15px;
    ">
        <div style="
            color:#20bfa9;
            font-size:12px;
            font-weight:800;
            letter-spacing:2px;
        ">
            WORKSPACE
        </div>
        <div style="
            color:white;
            font-size:21px;
            font-weight:800;
            margin-top:5px;
        ">
            Navigation
        </div>
        <div style="
            color:#b8c9d6;
            font-size:12px;
            margin-top:4px;
        ">
            Emergency Operations
        </div>
    </div>
    """,
    unsafe_allow_html=True
)

menu = st.sidebar.radio(
    "SELECT MODULE",
    menu_options,
    format_func=lambda option: (
        f"{menu_icons.get(option, '📌')}  {option}"
    ),
    key="main_navigation"
)



# --------------------------------------------------
# LOAD DATABASE RECORDS
# --------------------------------------------------

records = get_emergencies(current_user)

data = pd.DataFrame(
    [dict(record) for record in records]
)


# --------------------------------------------------
# 1. DASHBOARD
# --------------------------------------------------


# --------------------------------------------------
# 1. PROFESSIONAL EMERGENCY COMMAND CENTER
# --------------------------------------------------

if menu == "Dashboard":

    if not has_permission(current_user, "view_dashboard"):
        st.error("Access denied.")
        st.stop()

    # Dashboard Header
    st.markdown(
        """
        <div style="
            background: linear-gradient(120deg, #10243a, #183b52);
            padding: 28px;
            border-radius: 16px;
            margin-bottom: 25px;
        ">
            <div style="color:#20bfa9; font-size:13px;
                        font-weight:700; letter-spacing:2px;">
                CRISISCALL AI | COMMAND CENTER
            </div>
            <h1 style="color:#ffffff !important; margin:10px 0;">
                Emergency Operations Dashboard
            </h1>
            <p style="color:#d3e1eb; margin-bottom:0;">
                Monitor, analyze and manage emergency incident reports.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    # Calculate Dashboard Metrics
    total_reports = len(data)

    if total_reports > 0:

        high_priority = int(
            (data["priority"] == "High").sum()
        )

        pending_reports = int(
            (data["status"] == "Pending").sum()
        )

        reviewed_reports = int(
            (data["status"] == "Reviewed").sum()
        )

    else:

        high_priority = 0
        pending_reports = 0
        reviewed_reports = 0

    # KPI Cards
    st.markdown("### Incident Overview")

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric(
            label="Total Incidents",
            value=total_reports,
            delta="All saved reports"
            if total_reports > 0 else None
        )

    with col2:
        st.metric(
            label="High Priority Predictions",
            value=high_priority
        )

    with col3:
        st.metric(
            label="Pending Reports",
            value=pending_reports
        )

    with col4:
        st.metric(
            label="Reviewed Reports",
            value=reviewed_reports
        )

    st.markdown("---")

    # Analytics Section
    st.markdown("### Emergency Analytics")

    if not data.empty:

        chart_col1, chart_col2 = st.columns(2)

        with chart_col1:

            st.markdown("#### Emergency Categories")

            category_counts = (
                data["emergency_type"].value_counts()
            )

            st.bar_chart(
                category_counts,
                color="#20bfa9"
            )

        with chart_col2:

            st.markdown("#### Priority Distribution")

            priority_counts = (
                data["priority"].value_counts()
            )

            st.bar_chart(
                priority_counts,
                color="#183b52"
            )

        st.markdown("---")

        # Recent Incidents
        st.markdown("### Recent Incident Reports")

        recent_data = data.tail(5).iloc[::-1].copy()

        display_columns = [
            column for column in [
                "id",
                "emergency_type",
                "priority",
                "status",
                "created_at"
            ]
            if column in recent_data.columns
        ]

        if display_columns:

            st.dataframe(
                recent_data[display_columns],
                width="stretch",
                hide_index=True
            )

    else:

        st.info(
            "No emergency incidents have been recorded yet. "
            "Use Analyze Emergency Call to create your first report."
        )

    # Safety Information
    st.markdown("---")

    st.markdown(
        """
        <div style="
            background:#e9f7f5;
            border-left:5px solid #20bfa9;
            padding:18px;
            border-radius:10px;
        ">
            <h4 style="color:#10243a; margin-top:0;">
                Safety and Human Verification
            </h4>
            <p style="color:#34495e; margin-bottom:0;">
                AI predictions are experimental decision-support outputs.
                Every emergency report requires trained human assessment.
                CrisisCall AI does not dispatch emergency services.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )



# --------------------------------------------------
# 2. ANALYZE EMERGENCY CALL
# --------------------------------------------------

elif menu == "Analyze Emergency Call":

    if not has_permission(current_user, "analyze_emergency"):
        st.error("Access denied.")
        st.stop()

    # PROFESSIONAL ANALYSIS HEADER

    st.markdown(
        """
        <div style="
            background: linear-gradient(120deg, #10243a, #183b52);
            padding: 25px;
            border-radius: 15px;
            margin-bottom: 22px;
        ">
            <div style="color:#ffffff; font-size:12px;
                        font-weight:700; letter-spacing:2px;">
                CRISISCALL AI | INTELLIGENT ANALYSIS
            </div>
            <h2 class="analysis-title">
                Emergency Call Analysis
            </h2>
            <p style="color:#ffffff; margin:0;">
                Enter an emergency report to generate AI-assisted
                classification and priority predictions.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    # INCIDENT DESCRIPTION

    st.markdown("### Incident Description")

    st.info(
        "Provide clear details about the emergency, including "
        "the incident type, people involved and visible risks."
    )

    description = st.text_area(
        "Emergency call details",
        placeholder=(
            "Example: Two people are injured in a road accident. "
            "One person is unconscious and has severe bleeding."
        ),
        height=180,
        max_chars=2000
    )

    col1, col2 = st.columns(2)

    with col1:
        st.caption("Maximum length: 2,000 characters")

    with col2:
        st.caption(
            f"Characters entered: {len(description)} / 2000"
        )

    # ANALYZE EMERGENCY BUTTON

    if st.button(
        "Analyze Emergency",
        type="primary",
        use_container_width=True
    ):

        clean_description = description.strip()

        if not clean_description:
            st.error("Please enter an emergency description.")

        elif len(clean_description) > 2000:
            st.error("Description cannot exceed 2,000 characters.")

        else:
            try:
                result = analyze_call(clean_description)

                existing_reports = (
                    data["description"].tolist()
                    if not data.empty else []
                )

                duplicate_result = check_duplicate(
                    clean_description,
                    existing_reports
                )

                st.session_state["analysis_result"] = result
                st.session_state["analysis_description"] = clean_description
                st.session_state["duplicate_result"] = duplicate_result
                st.session_state["saved"] = False
                st.session_state["saved_incident_id"] = None

            except Exception:
                st.error(
                    "An unexpected error occurred during analysis. "
                    "Please try again."
                )

    # DISPLAY ANALYSIS RESULTS

    if "analysis_result" in st.session_state:

        result = st.session_state["analysis_result"]
        duplicate = st.session_state["duplicate_result"]

        st.markdown("---")

        # PROFESSIONAL RESULTS HEADER

        st.markdown(
            """
            <div class="results-header">
                <div class="results-label">ANALYSIS COMPLETE</div>
                <h2>Emergency Assessment Results</h2>
                <p>
                    AI-assisted incident classification
                    and assessment overview.
                </p>
            </div>
            """,
            unsafe_allow_html=True
        )

        # CATEGORY AND PRIORITY

        col1, col2 = st.columns(2)

        with col1:
            st.metric(
                "Emergency Category",
                result["emergency_type"]
            )

        with col2:
            st.metric(
                "Predicted Priority",
                result["predicted_priority"]
            )

        # MODEL SCORES

        st.write(
            "Category model score:",
            f'{result["category_confidence"]}%'
        )

        st.write(
            "Priority model score:",
            f'{result["priority_confidence"]}%'
        )

        st.caption(
            "Model scores are experimental and should not be "
            "interpreted as verified probabilities or reliable "
            "measures of emergency severity."
        )

        # CRITICAL INDICATORS

        st.write(
            "Critical Indicators:",
            ", ".join(result["critical_indicators"])
            if result["critical_indicators"]
            else "None detected"
        )

        st.write(
            "People Involved:",
            result["people_involved"]
            if result["people_involved"] is not None
            else "Not identified"
        )

        # SAFETY WARNINGS

        st.markdown("---")

        st.subheader("Safety Warnings")

        safety_warnings = result.get("safety_warnings", [])

        if safety_warnings:

            for warning in safety_warnings:
                st.error(f"⚠️ {warning}")

        else:

            st.success("No additional safety warnings detected.")

        st.caption(
            "Safety warnings are automated indicators for human attention. "
            "They are not validated emergency triage decisions."
        )

        # HUMAN REVIEW INFORMATION

        st.markdown("---")

        st.subheader("Human Review Information")

        st.warning(
            result.get(
                "review_status",
                "Pending Human Verification"
            )
        )

        review_reasons = result.get("review_reasons", [])

        st.write("**Reasons for Review:**")

        if review_reasons:

            for reason in review_reasons:
                st.write(f"- {reason}")

        else:

            st.write("No additional review indicators detected.")

        st.caption(
            "AI predictions are experimental. "
            "A human reviewer must verify every report. "
            "This system does not dispatch emergency services."
        )

        if result["human_review_required"]:

            st.warning("Human review required.")

        else:

            st.info(
                "Human review is still recommended for every report."
            )

        # DUPLICATE DETECTION

        st.markdown("---")

        st.subheader("Duplicate Detection")

        if duplicate["possible_duplicate"]:

            st.warning(
                "Possible duplicate report detected. "
                "Please ask a human reviewer to verify it."
            )

            st.write(
                "Similarity score:",
                f'{duplicate["similarity_score"]}%'
            )

            st.write(
                "Matched report:",
                duplicate["matched_report"]
            )

        else:

            st.success(
                "No possible duplicate found above the current threshold."
            )

            st.write(
                "Highest similarity score:",
                f'{duplicate["similarity_score"]}%'
            )

        st.caption(
            "Duplicate detection is an automated similarity check. "
            "It does not confirm that two reports describe the same incident."
        )

        # PDF REPORT DOWNLOAD

        st.markdown("---")

        st.subheader("Download Emergency Report")

        try:

            pdf_data = generate_pdf_report(
                description=st.session_state["analysis_description"],
                result=result,
                incident_id=st.session_state.get("saved_incident_id"),
                duplicate_result=duplicate
            )

            st.download_button(
                label="Download PDF Report",
                data=pdf_data,
                file_name="CrisisCall_Emergency_Report.pdf",
                mime="application/pdf"
            )

        except Exception as error:

            st.error(f"PDF generation error: {error}")

        # SAVE EMERGENCY REPORT

        st.markdown("---")

        if st.button(
            "Save Emergency Report",
            disabled=st.session_state.get("saved", False)
        ):

            if not has_permission(current_user, "analyze_emergency"):

                st.error("Access denied.")
                st.stop()

            try:

                incident_id = save_emergency(
                    description=st.session_state["analysis_description"],
                    emergency_type=result["emergency_type"],
                    priority=result["predicted_priority"],
                    critical_indicators=result["critical_indicators"],
                    people_involved=result["people_involved"],
                    human_review_required=result["human_review_required"],
                    user=current_user
                )

                st.session_state["saved_incident_id"] = incident_id
                st.session_state["saved"] = True

                st.success(
                    f"Emergency report saved! Incident ID: {incident_id}"
                )

                st.rerun()

            except Exception as error:

                st.error(f"Could not save report: {error}")

        if st.session_state.get("saved", False):

            st.success(
                "This report has already been saved. "
                f"Incident ID: {st.session_state['saved_incident_id']}"
            )




# --------------------------------------------------
# 3. INCIDENT RECORDS WITH SEARCH, FILTERS AND CSV EXPORT
# --------------------------------------------------

elif menu == "Incident Records":

    if not has_permission(current_user, "view_incidents"):
        st.error("Access denied.")
        st.stop()

    # PROFESSIONAL PAGE HEADER
    st.markdown(
        """
        <div class="results-header">
            <div style="color:#20bfa9; font-size:12px;
                        font-weight:700; letter-spacing:2px;">
                CRISISCALL AI | INCIDENT MANAGEMENT
            </div>
            <h2 style="color:#ffffff !important;
                       font-size:30px; margin:10px 0;">
                Emergency Incident Records
            </h2>
            <p style="color:#d3e1eb; margin:0;">
                Search, review and manage saved emergency reports.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    if data.empty:

        st.info("No emergency reports have been saved yet.")

    else:

        # SUMMARY METRICS
        total_reports = len(data)
        pending_reports = (data["status"] == "Pending").sum()
        reviewed_reports = (data["status"] == "Reviewed").sum()
        resolved_reports = (data["status"] == "Resolved").sum()

        st.markdown("### Incident Overview")

        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric("Total Reports", total_reports)

        with col2:
            st.metric("Pending", int(pending_reports))

        with col3:
            st.metric("Reviewed", int(reviewed_reports))

        with col4:
            st.metric("Resolved", int(resolved_reports))

        st.markdown("---")

        # SEARCH AND FILTER SECTION
        st.markdown("### Search & Filter Incidents")

        st.caption(
            "Find emergency reports using an incident ID, "
            "description, category, priority or status."
        )

        search_query = st.text_input(
            "Search Incident Records",
            placeholder="Enter incident ID or keywords...",
            key="incident_search"
        )

        col1, col2, col3 = st.columns(3)

        categories = ["All"] + sorted(
            data["emergency_type"].dropna().unique().tolist()
        )

        priorities = ["All"] + sorted(
            data["priority"].dropna().unique().tolist()
        )

        statuses = ["All"] + sorted(
            data["status"].dropna().unique().tolist()
        )

        with col1:
            selected_category = st.selectbox(
                "Emergency Category",
                categories,
                key="incident_category"
            )

        with col2:
            selected_priority = st.selectbox(
                "Predicted Priority",
                priorities,
                key="incident_priority"
            )

        with col3:
            selected_status = st.selectbox(
                "Report Status",
                statuses,
                key="incident_status"
            )

        filtered_data = data.copy()

        # SEARCH FILTER
        if search_query.strip():

            search_mask = (
                filtered_data["id"].astype(str).str.contains(
                    search_query.strip(),
                    case=False,
                    na=False
                )
                |
                filtered_data["description"].astype(str).str.contains(
                    search_query.strip(),
                    case=False,
                    na=False
                )
            )

            filtered_data = filtered_data[search_mask]

        # CATEGORY FILTER
        if selected_category != "All":

            filtered_data = filtered_data[
                filtered_data["emergency_type"] == selected_category
            ]

        # PRIORITY FILTER
        if selected_priority != "All":

            filtered_data = filtered_data[
                filtered_data["priority"] == selected_priority
            ]

        # STATUS FILTER
        if selected_status != "All":

            filtered_data = filtered_data[
                filtered_data["status"] == selected_status
            ]

        st.markdown("---")

        # INCIDENT TABLE
        col1, col2 = st.columns([3, 1])

        with col1:
            st.markdown("### Incident Register")

        with col2:
            st.metric("Matching Reports", len(filtered_data))

        if filtered_data.empty:

            st.warning("No matching incident reports found.")

        else:

            st.dataframe(
                filtered_data,
                width="stretch",
                hide_index=True,
                height=400
            )

        # CSV EXPORT - ADMIN ONLY
        if has_permission(current_user, "export_csv"):

            st.markdown("---")

            st.markdown("### Export Incident Records")

            st.caption(
                "Download all saved incident records, including "
                "human review information."
            )

            st.warning(
                "The CSV may contain sensitive incident and reviewer "
                "information. Only download and share it with authorized people."
            )

            csv_data = data.to_csv(
                index=False
            ).encode("utf-8-sig")

            st.download_button(
                label="📥 Download All Incident Records (CSV)",
                data=csv_data,
                file_name="CrisisCall_Incident_Records.csv",
                mime="text/csv",
                use_container_width=True
            )




# --------------------------------------------------
# 5. HUMAN REVIEW AND VERIFICATION
# --------------------------------------------------

elif menu == "Human Review & Verification":

    if not has_permission(current_user, "human_review"):
        st.error("Access denied.")
        st.stop()

    # PROFESSIONAL PAGE HEADER
    st.markdown(
        """
        <div class="results-header">
            <div style="color:#20bfa9; font-size:12px;
                        font-weight:700; letter-spacing:2px;">
                CRISISCALL AI | HUMAN VERIFICATION CENTER
            </div>
            <h2 style="color:#ffffff !important;
                       font-size:30px; margin:10px 0;">
                Human Review & Verification
            </h2>
            <p style="color:#d3e1eb; margin:0;">
                Review AI-generated emergency assessments and
                record verified human observations.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    if data.empty:

        st.info("No incident reports are available.")

    else:

        # REVIEW OVERVIEW
        total_incidents = len(data)

        reviewed_count = (
            data["reviewer_name"].notna()
            & data["reviewer_name"].astype(str).str.strip().ne("")
        ).sum()

        pending_review_count = total_incidents - reviewed_count

        st.markdown("### Review Overview")

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric("Total Incidents", total_incidents)

        with col2:
            st.metric("Human Reviewed", int(reviewed_count))

        with col3:
            st.metric("Awaiting Review", int(pending_review_count))

        st.markdown("---")

        # INCIDENT SELECTION
        st.markdown("### Select Incident for Review")

        incident_ids = data["id"].tolist()

        selected_id = st.selectbox(
            "Choose Incident ID",
            incident_ids,
            format_func=lambda x: f"Incident #{x}",
            key="human_review_incident_id"
        )

        selected_record = data[
            data["id"] == selected_id
        ].iloc[0]

        # INCIDENT DETAILS
        st.markdown("---")
        st.markdown("### Emergency Incident Information")

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric("Incident ID", int(selected_record["id"]))

        with col2:
            st.metric("Emergency Category", selected_record["emergency_type"])

        with col3:
            st.metric("Current Status", selected_record["status"])

        # PRIORITY DISPLAY
        priority = str(selected_record["priority"])

        st.markdown("#### AI Predicted Priority")

        if priority == "High":
            st.error("HIGH PRIORITY")

        elif priority == "Medium":
            st.warning("MEDIUM PRIORITY")

        else:
            st.success("LOW PRIORITY")

        st.markdown("#### Emergency Description")

        st.write(str(selected_record["description"]))

        st.caption(
            "AI-generated category and priority are preliminary predictions "
            "and must not replace professional emergency assessment."
        )

        # PREVIOUS REVIEW DETAILS
        reviewer_value = selected_record.get("reviewer_name")

        has_previous_review = (
            pd.notna(reviewer_value)
            and bool(str(reviewer_value).strip())
        )

        if has_previous_review:

            st.markdown("---")
            st.markdown("### Previous Review Record")

            col1, col2 = st.columns(2)

            with col1:
                st.write("**Reviewer Name**")
                st.write(str(reviewer_value))

            with col2:
                st.write("**Reviewed At**")
                reviewed_at = selected_record.get("reviewed_at")

                st.write(
                    str(reviewed_at)
                    if pd.notna(reviewed_at)
                    else "Not available"
                )

            st.write("**Previous Review Notes**")

            previous_notes = selected_record.get("review_notes")

            st.info(
                str(previous_notes)
                if pd.notna(previous_notes)
                and str(previous_notes).strip()
                else "No previous review notes available."
            )

        # HUMAN REVIEW FORM
        st.markdown("---")
        st.markdown("### Submit Human Verification")

        reviewer_name = current_user["username"]

        st.text_input(
            "Logged-in Reviewer",
            value=reviewer_name,
            disabled=True
        )

        st.caption(
            "Your authenticated username will automatically be "
            "associated with this review."
        )

        review_notes = st.text_area(
            "Human Review Observations",
            placeholder=(
                "Describe your observations, verification findings "
                "and any important information..."
            ),
            height=160,
            max_chars=5000,
            key="human_review_notes"
        )

        st.info(
            "Only submit after a human reviewer has actually checked "
            "the incident. A new submission replaces the previously "
            "saved reviewer details."
        )

        if st.button(
            "Submit Human Review",
            type="primary",
            use_container_width=True
        ):

            if not has_permission(current_user, "human_review"):
                st.error("Access denied.")
                st.stop()

            if not review_notes.strip():

                st.error("Please enter review notes before submitting.")

            else:

                try:

                    updated_rows = save_review_details(
                        incident_id=int(selected_id),
                        reviewer_name=reviewer_name.strip(),
                        review_notes=review_notes.strip(),
                        user=current_user
                    )

                    if updated_rows > 0:

                        st.success(
                            f"Human review successfully saved "
                            f"for Incident #{selected_id}!"
                        )

                        st.rerun()

                    else:

                        st.error("Incident record was not found.")

                except Exception as error:

                    st.error(
                        f"Could not save human review: {error}"
                    )




# --------------------------------------------------
# 6. ANALYTICS
# --------------------------------------------------

elif menu == "Analytics":

    if not has_permission(current_user, "view_analytics"):
        st.error("Access denied.")
        st.stop()

    # PROFESSIONAL PAGE HEADER
    st.markdown(
        """
        <div class="results-header">
            <div style="color:#20bfa9; font-size:12px;
                        font-weight:700; letter-spacing:2px;">
                CRISISCALL AI | INTELLIGENCE & INSIGHTS
            </div>
            <h2 style="color:#ffffff !important;
                       font-size:30px; margin:10px 0;">
                Emergency Analytics Dashboard
            </h2>
            <p style="color:#d3e1eb; margin:0;">
                Explore emergency patterns, predicted priorities
                and incident management statistics.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    if data.empty:

        st.info("No data available for analytics.")

    else:

        # DATA SUMMARY
        total_reports = len(data)

        category_counts = data["emergency_type"].value_counts()

        priority_counts = data["priority"].value_counts()

        status_counts = data["status"].value_counts()

        high_priority = (data["priority"] == "High").sum()

        reviewed_reports = (
            data["reviewer_name"].notna()
            & data["reviewer_name"].astype(str).str.strip().ne("")
        ).sum()

        # KPI CARDS
        st.markdown("### Emergency Overview")

        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric(
                "Total Reports",
                total_reports
            )

        with col2:
            st.metric(
                "High Priority",
                int(high_priority)
            )

        with col3:
            st.metric(
                "Categories",
                int(data["emergency_type"].nunique())
            )

        with col4:
            st.metric(
                "Human Reviewed",
                int(reviewed_reports)
            )

        st.markdown("---")

        # EMERGENCY CATEGORY ANALYSIS
        st.markdown("### Emergency Category Analysis")

        st.caption(
            "Number of saved reports across different emergency categories."
        )

        col1, col2 = st.columns([3, 2])

        with col1:

            st.markdown("#### Category Distribution")

            st.bar_chart(
                category_counts,
                horizontal=True,
                x_label="Number of Reports",
                y_label="Emergency Category"
            )

        with col2:

            st.markdown("#### Category Summary")

            st.dataframe(
                category_counts.rename("Total Reports"),
                width="stretch"
            )

        st.markdown("---")

        # PRIORITY ANALYSIS
        st.markdown("### Predicted Priority Analysis")

        st.caption(
            "Distribution of AI-predicted emergency priority levels."
        )

        col1, col2 = st.columns([3, 2])

        with col1:

            st.markdown("#### Priority Distribution")

            st.bar_chart(
                priority_counts,
                horizontal=True,
                x_label="Number of Reports",
                y_label="Predicted Priority"
            )

        with col2:

            st.markdown("#### Priority Summary")

            st.dataframe(
                priority_counts.rename("Total Reports"),
                width="stretch"
            )

        st.caption(
            "Priority values are experimental AI predictions, "
            "not validated emergency triage decisions."
        )

        st.markdown("---")

        # INCIDENT STATUS ANALYSIS
        st.markdown("### Incident Management Overview")

        col1, col2 = st.columns([3, 2])

        with col1:

            st.markdown("#### Incident Status Distribution")

            st.bar_chart(
                status_counts,
                horizontal=True,
                x_label="Number of Reports",
                y_label="Incident Status"
            )

        with col2:

            st.markdown("#### Status Summary")

            st.dataframe(
                status_counts.rename("Total Reports"),
                width="stretch"
            )

        st.markdown("---")

        # HUMAN REVIEW SUMMARY
        st.markdown("### Human Verification Summary")

        pending_review = total_reports - int(reviewed_reports)

        col1, col2 = st.columns(2)

        with col1:
            st.metric(
                "Reviewed Incidents",
                int(reviewed_reports)
            )

        with col2:
            st.metric(
                "Awaiting Human Review",
                pending_review
            )




# --------------------------------------------------
# 7. AUDIT LOGS - ADMIN ONLY
# --------------------------------------------------

elif menu == "Audit Logs":

    if not has_permission(current_user, "view_audit_logs"):
        st.error("Access denied. Admin permission required.")
        st.stop()

    # PROFESSIONAL PAGE HEADER
    st.markdown(
        """
        <div class="results-header">
            <div style="color:#20bfa9; font-size:12px;
                        font-weight:700; letter-spacing:2px;">
                CRISISCALL AI | SECURITY MONITORING
            </div>
            <h2 style="color:#ffffff !important;
                       font-size:30px; margin:10px 0;">
                System Audit Logs
            </h2>
            <p style="color:#d3e1eb; margin:0;">
                Monitor recorded user activities and administrative
                operations within CrisisCall AI.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    try:

        audit_records = get_audit_logs(current_user)

        audit_data = pd.DataFrame(
            [dict(record) for record in audit_records]
        )

        if audit_data.empty:

            st.info("No audit activities have been recorded yet.")

        else:

            # ACTIVITY OVERVIEW
            st.markdown("### Security Activity Overview")

            total_activities = len(audit_data)

            unique_users = (
                audit_data["username"].nunique()
                if "username" in audit_data.columns
                else 0
            )

            unique_actions = (
                audit_data["action"].nunique()
                if "action" in audit_data.columns
                else 0
            )

            col1, col2, col3 = st.columns(3)

            with col1:
                st.metric(
                    "Total Activities",
                    total_activities
                )

            with col2:
                st.metric(
                    "Active User Accounts",
                    int(unique_users)
                )

            with col3:
                st.metric(
                    "Activity Types",
                    int(unique_actions)
                )

            st.markdown("---")

            # AUDIT HISTORY
            st.markdown("### Recorded Activity History")

            st.caption(
                "Review the recorded activities performed by "
                "authorized application users."
            )

            display_columns = [
                "id",
                "username",
                "action",
                "details",
                "timestamp"
            ]

            available_columns = [
                column
                for column in display_columns
                if column in audit_data.columns
            ]

            st.dataframe(
                audit_data[available_columns],
                width="stretch",
                hide_index=True,
                height=450
            )

            st.markdown("---")

            # ACTIVITY SUMMARY
            if "action" in audit_data.columns:

                st.markdown("### Activity Type Summary")

                action_counts = audit_data["action"].value_counts()

                col1, col2 = st.columns([3, 2])

                with col1:

                    st.bar_chart(
                        action_counts,
                        horizontal=True,
                        x_label="Number of Activities",
                        y_label="Activity Type"
                    )

                with col2:

                    st.dataframe(
                        action_counts.rename("Total Activities"),
                        width="stretch"
                    )

            st.caption(
                "These logs provide an application-level activity "
                "history. They are not tamper-proof forensic records."
            )

    except PermissionError:

        st.error("Access denied. Admin permission required.")

    except Exception:

        st.error("Unable to load audit logs. Please try again.")

# --------------------------------------------------
# SIDEBAR FOOTER
# --------------------------------------------------

st.sidebar.markdown("---")

st.sidebar.caption(
    "CrisisCall AI | Educational Prototype"
)
