import hashlib
import streamlit as st
import pandas as pd

from src.dataset_loader import DatasetLoader
from src.dataset_profiler import DatasetProfiler
from src.validation_config import ValidationConfig
from src.validation_engine import ValidationEngine
from src.quality_score import QualityScoreCalculator
from src.recommendation_engine import RecommendationEngine
from src.review_manager import ReviewManager
from src.report_exporter import ReportExporter


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Data Quality Monitoring Platform",
    page_icon="📊",
    layout="wide"
)


# --------------------------------------------------
# APPLICATION HEADER
# --------------------------------------------------

st.title("Data Quality Monitoring Platform")

st.write(
    "Upload, assess, and improve dataset quality "
    "through configurable validation rules and "
    "reviewable correction suggestions."
)


# --------------------------------------------------
# INITIALISE APPLICATION COMPONENTS
# --------------------------------------------------

loader = DatasetLoader()
profiler = DatasetProfiler()
validation_engine = ValidationEngine()
quality_calculator = QualityScoreCalculator()
recommendation_engine = RecommendationEngine()
report_exporter = ReportExporter()

# --------------------------------------------------
# DATASET UPLOAD
# --------------------------------------------------

st.sidebar.header("Dataset Upload")

uploaded_file = st.sidebar.file_uploader(
    "Upload a CSV or Excel dataset",
    type=["csv", "xlsx"]
)


# --------------------------------------------------
# LOAD AND STORE DATASET
# --------------------------------------------------

if uploaded_file is None:

    st.info(
        "Please upload a CSV or Excel dataset "
        "to begin."
    )

    session_keys = [
        "original_data",
        "uploaded_filename",
        "file_fingerprint",
        "validation_findings",
        "validation_config",
        "quality_results",
        "correction_suggestions",
        "review_manager"
    ]

    for key in session_keys:
        st.session_state.pop(key, None)

    st.stop()


# Identify the uploaded file using its contents.
file_contents = uploaded_file.getvalue()

fingerprint = hashlib.sha256(
    file_contents
).hexdigest()


# Load the dataset only when a new file is uploaded.
if (
    "file_fingerprint" not in st.session_state
    or st.session_state["file_fingerprint"] != fingerprint
):

    # Clear results belonging to the previous dataset.
    previous_results = [
        "validation_findings",
        "validation_config",
        "quality_results",
        "correction_suggestions",
        "review_manager"
    ]

    for key in previous_results:
        st.session_state.pop(key, None)

    try:

        dataframe = loader.load_file(uploaded_file)

        # Preserve an independent copy of the uploaded dataset.
        st.session_state["original_data"] = (
            dataframe.copy(deep=True)
        )

        st.session_state["uploaded_filename"] = (
            uploaded_file.name
        )

        st.session_state["file_fingerprint"] = fingerprint

        st.success(
            f"Successfully uploaded: {uploaded_file.name}"
        )

    except (ValueError, RuntimeError, OSError) as error:

        st.error(f"Dataset loading failed: {error}")

        st.stop()


# Retrieve the stored original dataset.
original_data = st.session_state["original_data"]

st.success(
    f"Successfully loaded: "
    f"{st.session_state['uploaded_filename']}"
)


# --------------------------------------------------
# DATASET OVERVIEW
# --------------------------------------------------

st.header("Dataset Overview")

col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        "Total Records",
        original_data.shape[0]
    )

with col2:
    st.metric(
        "Total Columns",
        original_data.shape[1]
    )

with col3:
    st.metric(
        "Missing Values",
        int(original_data.isna().sum().sum())
    )


# --------------------------------------------------
# DATASET PREVIEW
# --------------------------------------------------

st.header("Dataset Preview")

st.write(
    "The following table displays the first "
    "10 records of your uploaded dataset."
)

st.dataframe(
    original_data.head(10),
    use_container_width=True
)


# --------------------------------------------------
# DATASET PROFILING
# --------------------------------------------------

profile_results = profiler.profile(original_data)

st.header("Dataset Quality Profile")

st.subheader("Dataset Summary")

col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        "Total Records",
        profile_results["row_count"]
    )

with col2:
    st.metric(
        "Total Columns",
        profile_results["column_count"]
    )

with col3:
    st.metric(
        "Duplicate Records",
        profile_results["duplicate_rows"]
    )


# --------------------------------------------------
# COLUMN-LEVEL PROFILE
# --------------------------------------------------

st.subheader("Column-Level Profile")

st.write(
    "This table summarises the structure and completeness "
    "of each variable in the uploaded dataset."
)

st.dataframe(
    profile_results["column_summary"],
    use_container_width=True,
    hide_index=True
)


# --------------------------------------------------
# NUMERICAL SUMMARY
# --------------------------------------------------

st.subheader("Numerical Summary")

if not profile_results["numeric_summary"].empty:

    st.write(
        "Descriptive statistics for numerical variables."
    )

    st.dataframe(
        profile_results["numeric_summary"],
        use_container_width=True,
        hide_index=True
    )

else:

    st.info(
        "No numerical columns were identified "
        "in this dataset."
    )


# --------------------------------------------------
# VALIDATION CONFIGURATION
# --------------------------------------------------

st.header("Data Validation")

st.write(
    "Select the validation checks you would like to "
    "perform on your dataset."
)

enabled_rules = st.multiselect(
    "Select validation rules",
    options=[
        "missing_values",
        "duplicates",
        "data_types",
        "numeric_ranges",
        "categories",
        "dates"
    ],
    default=[
        "missing_values",
        "duplicates",
        "data_types",
        "numeric_ranges",
        "categories",
        "dates"
    ],
    format_func=lambda rule: rule.replace("_", " ").title()
)


# --------------------------------------------------
# RUN DATA VALIDATION
# --------------------------------------------------

if st.button("Run Data Validation", type="primary"):

    config = ValidationConfig(
        enabled_rules=set(enabled_rules)
    )

    try:

        # Run selected validation rules.
        findings = validation_engine.validate(
            original_data,
            config
        )

        # Calculate overall and individual quality scores.
        quality_results = quality_calculator.calculate(
            original_data,
            findings,
            config
        )

        # Generate correction suggestions.
        suggestions = recommendation_engine.generate(
            original_data,
            findings,
            config
        )

        # Initialise the correction review manager.
        review_manager = ReviewManager(
            original_data,
            suggestions
        )

        # Store validation and review results.
        st.session_state["validation_findings"] = findings
        st.session_state["validation_config"] = config
        st.session_state["quality_results"] = quality_results
        st.session_state["correction_suggestions"] = suggestions
        st.session_state["review_manager"] = review_manager

        st.success(
            "Data validation completed successfully."
        )

    except (ValueError, TypeError) as error:

        st.error(f"Validation failed: {error}")


# --------------------------------------------------
# VALIDATION RESULTS
# --------------------------------------------------

if "validation_findings" in st.session_state:

    findings = st.session_state["validation_findings"]

    st.header("Validation Results")

    if findings:

        st.write(
            f"Detected {len(findings)} validation finding(s)."
        )

        findings_data = []

        for finding in findings:

            findings_data.append({
                "Validation Rule": finding.rule_name.replace(
                    "_", " "
                ).title(),
                "Issue": finding.message,
                "Severity": finding.severity.title(),
                "Column": finding.column or "Multiple columns",
                "Affected Records": finding.issue_count
            })

        findings_df = pd.DataFrame(findings_data)

        st.dataframe(
            findings_df,
            use_container_width=True,
            hide_index=True
        )

    else:

        st.success(
            "No data quality issues were identified "
            "by the selected validation rules."
        )


# --------------------------------------------------
# OVERALL DATA QUALITY SCORE
# --------------------------------------------------

if "quality_results" in st.session_state:

    quality_results = st.session_state["quality_results"]

    st.header("Overall Data Quality Score")

    overall_score = quality_results["overall_score"]

    if overall_score is not None:

        st.metric(
            "Data Quality Score",
            f"{overall_score:.2f}%"
        )

        st.write(
            "This score represents the average performance "
            "across the applicable validation rules."
        )

        # ----------------------------------------------
        # INDIVIDUAL RULE SCORES
        # ----------------------------------------------

        st.subheader("Quality Scores by Validation Rule")

        rule_scores = quality_results["rule_scores"]

        if rule_scores:

            rule_score_df = pd.DataFrame([
                {
                    "Validation Rule": rule.replace(
                        "_", " "
                    ).title(),
                    "Quality Score": f"{score:.2f}%"
                }
                for rule, score in rule_scores.items()
            ])

            st.dataframe(
                rule_score_df,
                use_container_width=True,
                hide_index=True
            )

        else:

            st.info(
                "No individual rule scores are available."
            )

    else:

        st.info(
            "No applicable validation rules were available "
            "to calculate an overall quality score."
        )


# --------------------------------------------------
# CORRECTION SUGGESTIONS AND REVIEW
# --------------------------------------------------

if "correction_suggestions" in st.session_state:

    suggestions = st.session_state["correction_suggestions"]

    review_manager = st.session_state["review_manager"]

    st.header("Suggested Data Corrections")

    if suggestions:

        st.write(
            f"{len(suggestions)} possible correction(s) "
            "have been identified for your review."
        )

        # ----------------------------------------------
        # SUGGESTION SUMMARY
        # ----------------------------------------------

        suggestions_data = []

        for suggestion in suggestions:

            suggestions_data.append({
                "Suggestion ID": suggestion.suggestion_id,
                "Validation Rule": suggestion.rule_name.replace(
                    "_", " "
                ).title(),
                "Column": suggestion.column,
                "Record": suggestion.row_index,
                "Original Value": str(suggestion.original_value),
                "Suggested Value": str(suggestion.suggested_value),
                "Explanation": suggestion.explanation,
                "Status": suggestion.status.title()
            })

        suggestions_df = pd.DataFrame(suggestions_data)

        st.dataframe(
            suggestions_df,
            use_container_width=True,
            hide_index=True
        )

        # ----------------------------------------------
        # INDIVIDUAL SUGGESTION REVIEW
        # ----------------------------------------------

        st.subheader("Review Individual Corrections")

        st.write(
            "Examine each proposed correction and decide "
            "whether to approve or reject it."
        )

        for suggestion in suggestions:

            with st.container(border=True):

                st.markdown(
                    f"**{suggestion.rule_name.replace('_', ' ').title()}**"
                )

                st.write(
                    f"Column: **{suggestion.column}**"
                )

                st.write(
                    f"Record: **{suggestion.row_index}**"
                )

                col1, col2 = st.columns(2)

                with col1:
                    st.write("Original value")
                    st.code(str(suggestion.original_value))

                with col2:
                    st.write("Suggested value")
                    st.code(str(suggestion.suggested_value))

                st.caption(suggestion.explanation)

                st.write(
                    f"Review status: **{suggestion.status.title()}**"
                )

                if suggestion.status == "pending":

                    approve_col, reject_col = st.columns(2)

                    with approve_col:

                        if st.button(
                            "Approve Correction",
                            key=f"approve_{suggestion.suggestion_id}",
                            type="primary",
                            use_container_width=True
                        ):

                            try:

                                review_manager.approve(
                                    suggestion.suggestion_id
                                )

                                st.rerun()

                            except (ValueError, KeyError) as error:

                                st.error(
                                    f"Could not approve correction: {error}"
                                )

                    with reject_col:

                        if st.button(
                            "Reject Correction",
                            key=f"reject_{suggestion.suggestion_id}",
                            use_container_width=True
                        ):

                            try:

                                review_manager.reject(
                                    suggestion.suggestion_id
                                )

                                st.rerun()

                            except (ValueError, KeyError) as error:

                                st.error(
                                    f"Could not reject correction: {error}"
                                )

        # ----------------------------------------------
        # REVIEW SUMMARY
        # ----------------------------------------------

        st.subheader("Correction Review Summary")

        approved_count = sum(
            suggestion.status == "approved"
            for suggestion in suggestions
        )

        rejected_count = sum(
            suggestion.status == "rejected"
            for suggestion in suggestions
        )

        pending_count = sum(
            suggestion.status == "pending"
            for suggestion in suggestions
        )

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric("Approved", approved_count)

        with col2:
            st.metric("Rejected", rejected_count)

        with col3:
            st.metric("Pending", pending_count)

    else:

        st.info(
            "No reliable correction suggestions were generated "
            "for the identified issues."
        )


# --------------------------------------------------
# REVIEWED DATASET
# --------------------------------------------------

if "review_manager" in st.session_state:

    st.header("Reviewed Dataset")

    st.write(
        "This dataset contains the corrections that "
        "have been individually approved. Rejected and "
        "pending suggestions are not applied."
    )

    reviewed_data = (
        st.session_state["review_manager"].get_working_data()
    )

    st.dataframe(
        reviewed_data,
        use_container_width=True
    )

    if st.session_state["review_manager"]:

        approved_count = sum(
            suggestion.status == "approved"
            for suggestion in st.session_state["correction_suggestions"]
        )

        if approved_count > 0:

            st.success(
                f"{approved_count} approved correction(s) "
                "have been applied to the reviewed dataset."
            )

        else:

            st.info(
                "No corrections have been approved yet. "
                "The reviewed dataset remains unchanged."
            )


# --------------------------------------------------
# REPORT EXPORT
# --------------------------------------------------

if (
    "validation_findings" in st.session_state
    and "quality_results" in st.session_state
    and "review_manager" in st.session_state
):

    st.header("Download Reports")

    st.write(
        "Download a comprehensive Excel report or "
        "export the reviewed dataset as a CSV file."
    )

    findings = st.session_state["validation_findings"]

    suggestions = st.session_state["correction_suggestions"]

    quality_results = st.session_state["quality_results"]

    reviewed_data = (
        st.session_state["review_manager"].get_working_data()
    )

    col1, col2 = st.columns(2)

    # ----------------------------------------------
    # EXCEL REPORT
    # ----------------------------------------------

    with col1:

        excel_report = report_exporter.export_excel(
            findings=findings,
            suggestions=suggestions,
            quality_score=quality_results,
            reviewed_dataset=reviewed_data
        )

        st.download_button(
            label="Download Excel Report",
            data=excel_report,
            file_name="data_quality_report.xlsx",
            mime=(
                "application/vnd.openxmlformats-officedocument."
                "spreadsheetml.sheet"
            ),
            use_container_width=True
        )

    # ----------------------------------------------
    # REVIEWED DATASET CSV
    # ----------------------------------------------

    with col2:

        csv_report = report_exporter.export_csv(
            reviewed_data
        )

        st.download_button(
            label="Download Reviewed Dataset (CSV)",
            data=csv_report,
            file_name="reviewed_dataset.csv",
            mime="text/csv",
            use_container_width=True
        )
