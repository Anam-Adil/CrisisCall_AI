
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
    save_review_details
)

from modules.authentication import (
    create_auth_table,
    users_exist,
    create_initial_accounts,
    authenticate_user
)


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="CrisisCall AI",
    page_icon="🚨",
    layout="wide"
)

# Initialize existing database and authentication table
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


if st.session_state["user"] is None:

    st.title("🚨 CrisisCall AI")
    st.subheader("Secure Login")

    with st.form("login_form"):

        username = st.text_input("Username")

        password = st.text_input(
            "Password",
            type="password"
        )

        login_button = st.form_submit_button("Login")

    if login_button:

        user = authenticate_user(username, password)

        if user:

            st.session_state["user"] = user

            st.success("Login successful!")
            st.rerun()

        else:

            st.error("Invalid username or password.")

    st.stop()


# --------------------------------------------------
# LOGGED-IN USER
# --------------------------------------------------

current_user = st.session_state["user"]

st.sidebar.success(
    f"Logged in: {current_user['username']} ({current_user['role']})"
)

if st.sidebar.button("Logout"):

    st.session_state.clear()
    st.rerun()


st.title("🚨 CrisisCall AI")

st.subheader("Intelligent Emergency Call Analysis System")

st.warning(
    "Educational prototype only. AI results are experimental. "
    "All emergency assessments require trained human review. "
    "This application does not dispatch emergency services."
)


# --------------------------------------------------
# ROLE-BASED SIDEBAR NAVIGATION
# --------------------------------------------------

if current_user["role"] == "Admin":

    menu_options = [
        "Dashboard",
        "Analyze Emergency Call",
        "Incident Records",
        "Manage Incident Status",
        "Human Review & Verification",
        "Analytics"
    ]

else:

    menu_options = [
        "Dashboard",
        "Analyze Emergency Call",
        "Incident Records",
        "Human Review & Verification",
        "Analytics"
    ]


menu = st.sidebar.radio(
    "Navigation",
    menu_options
)


# --------------------------------------------------
# LOAD DATABASE RECORDS
# --------------------------------------------------

records = get_emergencies()

data = pd.DataFrame(
    [dict(record) for record in records]
)


# --------------------------------------------------
# 1. DASHBOARD
# --------------------------------------------------

if menu == "Dashboard":

    st.header("Dashboard")

    total_reports = len(data)

    if total_reports > 0:

        high_priority = int(
            (data["priority"] == "High").sum()
        )

        pending_reports = int(
            (data["status"] == "Pending").sum()
        )

    else:

        high_priority = 0
        pending_reports = 0

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Total Reports",
        total_reports
    )

    col2.metric(
        "High Priority Predictions",
        high_priority
    )

    col3.metric(
        "Pending Reports",
        pending_reports
    )

    st.markdown("---")

    st.info(
        "Use Analyze Emergency Call to analyze and save a new report."
    )


# --------------------------------------------------
# 2. ANALYZE EMERGENCY CALL
# --------------------------------------------------

elif menu == "Analyze Emergency Call":

    st.header("Analyze Emergency Call")

    description = st.text_area(
        "Enter emergency call description:",
        placeholder=(
            "Example: Two people are injured in a road accident. "
            "One person is unconscious and has severe bleeding."
        ),
        height=150,
        max_chars=2000
    )

    st.caption("Maximum description length: 2,000 characters.")

    if st.button("Analyze Emergency", type="primary"):

        clean_description = description.strip()

        if not clean_description:

            st.error("Please enter an emergency description.")

        elif len(clean_description) > 2000:

            st.error(
                "Description cannot exceed 2,000 characters."
            )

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

        st.subheader("AI Analysis Results")

        col1, col2 = st.columns(2)

        col1.metric(
            "Emergency Category",
            result["emergency_type"]
        )

        col2.metric(
            "Predicted Priority",
            result["predicted_priority"]
        )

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

            try:

                incident_id = save_emergency(
                    description=st.session_state["analysis_description"],
                    emergency_type=result["emergency_type"],
                    priority=result["predicted_priority"],
                    critical_indicators=result["critical_indicators"],
                    people_involved=result["people_involved"],
                    human_review_required=result["human_review_required"]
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

    st.header("Emergency Incident Records")

    if data.empty:

        st.info("No emergency reports have been saved yet.")

    else:

        st.subheader("Search and Filter Reports")

        search_query = st.text_input(
            "Search by Incident ID or Description",
            placeholder="Example: 5 or building fire"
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
                categories
            )

        with col2:

            selected_priority = st.selectbox(
                "Predicted Priority",
                priorities
            )

        with col3:

            selected_status = st.selectbox(
                "Report Status",
                statuses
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

        st.write(
            f"**Matching Reports:** {len(filtered_data)}"
        )

        if filtered_data.empty:

            st.warning("No matching incident reports found.")

        else:

            st.dataframe(
                filtered_data,
                width="stretch",
                hide_index=True
            )

        # CSV EXPORT - ADMIN ONLY

        if current_user["role"] == "Admin":

            st.markdown("---")

            st.subheader("Export Incident Records")

            st.write(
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
                mime="text/csv"
            )


# --------------------------------------------------
# 4. MANAGE INCIDENT STATUS - ADMIN ONLY
# --------------------------------------------------

elif menu == "Manage Incident Status":

    if current_user["role"] != "Admin":

        st.error("Access denied. Admin permission required.")
        st.stop()

    st.header("Manage Incident Status")

    st.write(
        "Select an incident and update its administrative review status."
    )

    if data.empty:

        st.info("No incident records are available.")

    else:

        incident_ids = data["id"].tolist()

        selected_id = st.selectbox(
            "Select Incident ID",
            incident_ids
        )

        selected_record = data[
            data["id"] == selected_id
        ].iloc[0]

        st.markdown("---")

        st.subheader("Selected Incident Details")

        col1, col2 = st.columns(2)

        col1.metric(
            "Incident ID",
            int(selected_record["id"])
        )

        col2.metric(
            "Current Status",
            selected_record["status"]
        )

        st.write(
            "**Emergency Category:**",
            selected_record["emergency_type"]
        )

        st.write(
            "**Predicted Priority:**",
            selected_record["priority"]
        )

        st.write(
            "**Emergency Description:**",
            selected_record["description"]
        )

        st.markdown("---")

        st.subheader("Update Status")

        status_options = [
            "Pending",
            "Reviewed",
            "Resolved"
        ]

        current_status = selected_record["status"]

        selected_new_status = st.selectbox(
            "Choose New Status",
            status_options,
            index=(
                status_options.index(current_status)
                if current_status in status_options
                else 0
            )
        )

        st.info(
            "Status changes are administrative tracking only. "
            "A human reviewer must perform the actual review."
        )

        if st.button(
            "Save Status Changes",
            type="primary"
        ):

            try:

                if selected_new_status == current_status:

                    st.info("The incident already has this status.")

                else:

                    updated_rows = update_emergency_status(
                        int(selected_id),
                        selected_new_status
                    )

                    if updated_rows > 0:

                        st.success(
                            f"Incident {selected_id} status updated to "
                            f"{selected_new_status}!"
                        )

                        st.rerun()

                    else:

                        st.error("Incident record was not found.")

            except Exception as error:

                st.error(
                    f"Could not update incident status: {error}"
                )


# --------------------------------------------------
# 5. HUMAN REVIEW AND VERIFICATION
# --------------------------------------------------

elif menu == "Human Review & Verification":

    st.header("Human Review & Verification")

    st.write(
        "Review emergency reports and record human observations."
    )

    if data.empty:

        st.info("No incident reports are available.")

    else:

        incident_ids = data["id"].tolist()

        selected_id = st.selectbox(
            "Select Incident ID",
            incident_ids,
            key="human_review_incident_id"
        )

        selected_record = data[
            data["id"] == selected_id
        ].iloc[0]

        st.markdown("---")

        st.subheader("Incident Details")

        col1, col2 = st.columns(2)

        col1.metric(
            "Incident ID",
            int(selected_record["id"])
        )

        col2.metric(
            "Current Status",
            selected_record["status"]
        )

        st.write(
            "**Emergency Category:**",
            selected_record["emergency_type"]
        )

        st.write(
            "**Predicted Priority:**",
            selected_record["priority"]
        )

        st.write(
            "**Emergency Description:**",
            selected_record["description"]
        )

        # DISPLAY EXISTING REVIEW DETAILS

        if pd.notna(selected_record.get("reviewer_name")):

            st.markdown("---")

            st.subheader("Previous Review Details")

            st.write(
                "**Reviewer Name:**",
                selected_record["reviewer_name"]
            )

            st.write(
                "**Review Notes:**",
                selected_record["review_notes"]
                if pd.notna(selected_record["review_notes"])
                else "No notes available"
            )

            st.write(
                "**Reviewed At:**",
                selected_record["reviewed_at"]
                if pd.notna(selected_record["reviewed_at"])
                else "Not available"
            )

        # --------------------------------------------------
        # HUMAN REVIEW FORM - CORRECTED INDENTATION
        # --------------------------------------------------

        st.markdown("---")

        st.subheader("Reviewer Information")

        reviewer_name = current_user["username"]

        st.text_input(
            "Logged-in Reviewer",
            value=reviewer_name,
            disabled=True
        )

        st.caption(
            "Your logged-in username will automatically be saved "
            "with this human review."
        )

        review_notes = st.text_area(
            "Review Notes",
            placeholder="Enter human review observations...",
            height=120
        )

        st.info(
            "Submit this form only after a human reviewer "
            "has actually checked the incident. Submitting a new review "
            "will replace the previously saved reviewer details."
        )

        if st.button(
            "Submit Human Review",
            type="primary"
        ):

            if not review_notes.strip():

                st.error("Please enter review notes.")

            else:

                try:

                    updated_rows = save_review_details(
                        incident_id=int(selected_id),
                        reviewer_name=reviewer_name.strip(),
                        review_notes=review_notes.strip()
                    )

                    if updated_rows > 0:

                        st.success(
                            f"Human review saved for Incident "
                            f"{selected_id}!"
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

    st.header("Emergency Analytics")

    if data.empty:

        st.info("No data available for analytics.")

    else:

        st.subheader("Emergency Categories")

        category_counts = data["emergency_type"].value_counts()

        st.bar_chart(category_counts)

        st.subheader("Priority Distribution")

        priority_counts = data["priority"].value_counts()

        st.bar_chart(priority_counts)

        st.metric(
            "Total Emergency Reports",
            len(data)
        )


# --------------------------------------------------
# SIDEBAR FOOTER
# --------------------------------------------------

st.sidebar.markdown("---")

st.sidebar.caption(
    "CrisisCall AI | Educational Prototype"
)
