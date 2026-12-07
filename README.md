# Data Quality Monitoring and Validation Platform

## 1. Project Overview

The Data Quality Monitoring and Validation Platform is a Python-based application developed to help users assess, monitor and improve the quality of datasets.

The platform allows users to upload CSV and Excel files, examine dataset characteristics, configure validation rules, identify data quality issues, calculate quality scores and receive suggestions for possible corrections.

Users can review each suggested correction individually by approving or rejecting it. Approved corrections are applied to a separate working copy, ensuring that the original uploaded dataset remains unchanged.

The application is built using Python, Streamlit and pandas, following object-oriented programming principles.

## 2. Project Objectives

The main objectives of the project are to:

- Develop an application that accepts CSV and Excel datasets.
- Profile datasets to understand their structure and characteristics.
- Implement configurable data validation rules.
- Identify and classify data quality issues.
- Calculate overall and rule-specific data quality scores.
- Generate recommendations for correcting selected data quality issues.
- Allow users to review and approve or reject individual correction suggestions.
- Generate downloadable data quality reports.

## 3. Key Features

### 3.1 Dataset Upload and Preview
- Upload CSV and Excel (`.xlsx`) files.
- Display dataset dimensions and missing-value counts.
- Preview uploaded records.

### 3.2 Dataset Profiling
- Summarise the number of records and columns.
- Identify duplicate records.
- Generate column-level summaries.
- Display descriptive statistics for numerical variables.

### 3.3 Configurable Data Validation

The application supports six validation rules:

1. **Missing Values:** Identifies missing observations in dataset columns.
2. **Duplicate Records:** Identifies duplicate records.
3. **Data Types:** Checks whether values conform to configured data types.
4. **Numeric Ranges:** Identifies numerical values outside configured limits.
5. **Category Consistency:** Checks whether categorical values belong to configured allowed categories.
6. **Date Validation:** Checks date values against configured date formats.

Users can select which validation rules to execute.

### 3.4 Data Quality Scoring

The platform calculates:
- Individual quality scores for applicable validation rules.
- An overall data quality score based on the average of applicable rule scores.

### 3.5 Correction Recommendations

The recommendation engine generates possible corrections for selected issues, including:
- Median-based recommendations for missing numerical values.
- Mode-based recommendations for missing categorical values where a clear mode exists.
- Suggestions for correcting categorical inconsistencies.
- Safe data type conversion suggestions.

Recommendations are presented for user review rather than being applied automatically.

### 3.6 Correction Review

Users can:
- Approve individual correction suggestions.
- Reject individual correction suggestions.
- View the status of each suggestion.
- Examine the dataset after approved corrections have been applied.

The original uploaded dataset is preserved.

### 3.7 Report Exporting

The platform supports two export formats:

**Excel report:** Contains four worksheets:
- Validation Findings
- Correction Suggestions
- Quality Score
- Reviewed Dataset

**CSV export:** Provides a downloadable copy of the reviewed dataset.

## 4. Technologies Used

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| Streamlit | Interactive application interface |
| pandas | Dataset manipulation and analysis |
| NumPy | Numerical operations |
| openpyxl | Excel file processing and report generation |
| pytest | Automated testing |

## 5. Project Structure

The project follows a modular structure to separate application functionality and support maintainability.

```text
Data_Quality_Monitoring_Platform/
│
├── app.py
├── README.md
├── requirements.txt
│
├── src/
│   ├── __init__.py
│   ├── dataset_loader.py
│   ├── dataset_profiler.py
│   ├── models.py
│   ├── validation_config.py
│   ├── validation_engine.py
│   ├── severity_calculator.py
│   ├── quality_score.py
│   ├── recommendation_engine.py
│   ├── review_manager.py
│   ├── report_exporter.py
│   │
│   └── rules/
│       ├── base_rule.py
│       ├── missing_values.py
│       ├── duplicates.py
│       ├── data_types.py
│       ├── numeric_ranges.py
│       ├── categories.py
│       └── dates.py
│
└── tests/
    └── [Automated test modules]
```

## 6. Installation and Setup

### Prerequisites

- Python 3.10 or later.
- pip package manager.
- Visual Studio Code or another Python-compatible development environment.

### Step 1: Clone or download the project

Obtain the project files and open the project directory in your development environment.

### Step 2: Create a virtual environment

```bash
python -m venv .venv
```

### Step 3: Activate the virtual environment

For Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### Step 4: Install dependencies

```bash
python -m pip install -r requirements.txt
```

### Step 5: Run the application

```bash
python -m streamlit run app.py
```

Streamlit will provide a local address through which the application can be accessed in a web browser.

## 7. Running Automated Tests

The project uses pytest for automated testing.

To execute the complete test suite, run:

```bash
python -m pytest -v
```

The current test suite contains 129 tests, all of which passed during the latest recorded test run.

Additional manual integration and edge-case tests were conducted to assess the complete application workflow.

These included:
- Uploading and validating datasets containing quality issues.
- Testing clean datasets.
- Testing datasets containing only categorical variables.
- Testing empty datasets.
- Approving and rejecting correction suggestions.
- Checking that the original dataset remains unchanged.
- Verifying Excel and CSV report downloads.

## 8. Application Workflow

The platform follows this general workflow:

1. The user uploads a CSV or Excel dataset.
2. The application loads and previews the dataset.
3. Dataset profiling summarises its characteristics.
4. The user selects the required validation rules.
5. The validation engine executes the selected checks.
6. The quality score calculator determines individual and overall scores.
7. The recommendation engine generates possible corrections.
8. The user reviews and approves or rejects individual suggestions.
9. The review manager applies approved corrections to a separate working dataset.
10. The report exporter generates downloadable reports.

## 9. Object-Oriented Programming Design

The project applies object-oriented programming principles through the use of classes and modular components.

Key examples include:

- **Encapsulation:** Related data and operations are organised within classes such as `DatasetLoader`, `ValidationEngine` and `ReviewManager`.
- **Abstraction:** The base validation rule defines a common interface for individual validation rules.
- **Inheritance:** Specific validation rules extend the shared validation rule base class.
- **Polymorphism:** The validation engine executes different validation rule implementations through a common interface.

The application also uses data classes to represent validation findings and correction suggestions.

## 10. Current Limitations

The platform has some limitations:

- Automatic correction recommendations are available only for selected issue types.
- Users must review correction suggestions before they are applied.
- Validation rules depend on the configuration supplied by the user.
- The application currently supports CSV and `.xlsx` file formats.
- The overall quality score is an aggregate measure and may not capture every dimension of dataset quality.
- Empty datasets currently receive a quality score of 0%.

## 11. Conclusion

The Data Quality Monitoring and Validation Platform provides an integrated approach to examining and improving dataset quality.

By combining dataset profiling, configurable validation, quality scoring, correction recommendations, user review and report generation, the application helps users identify potential data quality problems and make informed decisions about correcting them.

The modular design also supports future improvements and the addition of further validation and data management capabilities.
