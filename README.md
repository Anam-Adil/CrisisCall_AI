# CrisisCall AI
## Intelligent Emergency Call Analysis & Prioritization System

**An AI-powered emergency call analysis and decision-support prototype using Machine Learning, Natural Language Processing, and Streamlit.**

---

## 1. Project Overview

CrisisCall AI is an intelligent emergency call analysis system designed to help emergency operators analyze, classify, and organize emergency incident reports.

The system uses Natural Language Processing (NLP) and Machine Learning (ML) to analyze emergency descriptions, predict emergency categories, estimate incident priorities, detect critical indicators, and extract important information.

It also provides a dashboard for incident management, human verification, analytics, and emergency report generation.

**Important:** CrisisCall AI is an educational decision-support prototype. It does not replace trained emergency personnel or official emergency dispatch procedures.

## 2. Problem Statement

Emergency operators may receive multiple reports containing incomplete, unclear, or unstructured information.

Manually reviewing and organizing these reports can be challenging.

CrisisCall AI aims to demonstrate how AI can assist operators by:

- Automatically classifying emergency incidents.
- Estimating incident priority.
- Identifying important emergency indicators.
- Extracting relevant information.
- Detecting potentially duplicate reports.
- Organizing incidents for human review.

## 3. Project Objectives

- Apply NLP and Machine Learning to emergency descriptions.
- Classify emergency incidents into predefined categories.
- Predict possible emergency priority levels.
- Extract important emergency information.
- Provide safety warnings for human attention.
- Maintain organized incident records.
- Support human verification and incident management.
- Generate emergency reports and analytics.

## 4. Main Features

### AI and Machine Learning
- Emergency Type Classification.
- Machine Learning Priority Prediction.
- Critical Indicator Detection.
- Emergency Information Extraction.
- Experimental Model Confidence Scores.

### Incident Management
- Emergency Management Dashboard.
- Incident Records and Search.
- Incident Status Management.
- Duplicate Report Detection.
- Emergency Analytics.
- CSV Export for Administrators.

### Human Verification
- Mandatory Human Review.
- Reviewer Notes and Verification.
- Safety Warnings for Important Indicators.
- Review Status Tracking.

### Security and Administration
- Admin and Reviewer Roles.
- Password Hashing.
- Login Attempt Lockout.
- Role-Based Access Control.
- Audit Logging.

### Reporting
- Emergency PDF Report Generation.
- Model Evaluation Reports.
- Confusion Matrix Visualizations.
- Model Evaluation Summary.

## 5. Emergency Categories and Priority Levels

The system classifies emergency incidents into five categories:

1. Crime
2. Fire
3. Medical
4. Other
5. Road Accident

The Machine Learning priority model predicts three priority levels:

- High
- Medium
- Low

These are experimental model predictions, not validated emergency triage decisions.

## 6. AI and Machine Learning Methodology

### Step 1: Dataset Preparation

The project uses an emergency dataset containing 151 records.

The dataset includes emergency descriptions, emergency categories, and priority labels.

### Step 2: Text Preprocessing

Emergency descriptions are cleaned and prepared for Machine Learning.

The preprocessing workflow includes text cleaning and preparation for feature extraction.

### Step 3: Feature Extraction

TF-IDF (Term Frequency–Inverse Document Frequency) converts emergency descriptions into numerical features.

The model uses unigram and bigram features.

### Step 4: Model Training

The project uses:

**Logistic Regression**

Two separate classification models are trained:

- Emergency Type Classification Model.
- Emergency Priority Classification Model.

The models use balanced class weights and are evaluated using a stratified train-test split.

### Step 5: Prediction

When an emergency description is submitted, the system:

1. Analyzes the description.
2. Predicts its emergency category.
3. Estimates its priority.
4. Extracts important information.
5. Detects critical indicators.
6. Generates safety warnings when relevant indicators are detected.
7. Requires human verification.

### Step 6: Human Verification

AI-generated results are presented for human review.

Authorized users can review incidents, add notes, and track verification status.

## 7. Model Evaluation Results

The models were evaluated using a test set of 38 records from the 151-record dataset.

| Evaluation Metric | Emergency Type | Priority |
|---|---:|---:|
| Accuracy | 89.47% | 55.26% |
| Precision | 90.56% | 53.33% |
| Recall | 90.29% | 53.05% |
| F1-Score | 89.74% | 51.36% |

### Evaluation Analysis

- The Emergency Type Classification Model achieved 89.47% accuracy on the test set.
- The Priority Prediction Model achieved 55.26% accuracy.
- Medium-priority classification needs further improvement.
- The limited dataset size means these results should be treated as preliminary.

**Note:** These results do not establish real-world emergency triage accuracy or operational reliability.

## 8. Technologies Used

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| Scikit-learn | Machine Learning |
| NLP | Emergency text analysis |
| TF-IDF | Text feature extraction |
| Logistic Regression | Classification |
| Pandas | Dataset processing |
| Streamlit | Web application interface |
| SQLite | Database management |
| Plotly | Data visualization |
| Pytest | Automated testing |

## 9. Project Structure

```text
CrisisCall_AI/
│
├── app.py
├── requirements.txt
├── README.md
│
├── data/
│   └── emergency_data.csv
│
├── models/
│   ├── category_model.pkl
│   ├── priority_model.pkl
│   ├── category_model_backup.pkl
│   └── priority_model_backup.pkl
│
├── modules/
│   ├── authentication.py
│   ├── access_control.py
│   ├── preprocessing.py
│   ├── train_models.py
│   ├── evaluate_models.py
│   ├── prediction.py
│   ├── information_extraction.py
│   ├── priority_engine.py
│   ├── duplicate_detection.py
│   └── pdf_report.py
│
├── database/
│   ├── db.py
│   └── crisiscall.db
│
├── reports/
│   ├── emergency_type_report.txt
│   ├── priority_report.txt
│   ├── emergency_type_confusion_matrix.png
│   ├── priority_confusion_matrix.png
│   └── model_evaluation_summary.csv
│
└── tests/
    ├── test_authentication.py
    ├── test_access_control.py
    ├── test_database.py
    ├── test_duplicate_detection.py
    ├── test_information_extraction.py
    ├── test_pdf_report.py
    ├── test_prediction.py
    ├── test_preprocessing.py
    └── test_priority_engine.py
```

*The structure above highlights the main project files; additional supporting files may also exist.*

## 10. Installation and Execution

### Prerequisites

- Python 3.11 or compatible version.
- Visual Studio Code (recommended).
- pip package manager.

### Step 1: Clone or Download

Download the project or clone its GitHub repository.

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

### Step 2: Open the Project Directory

```bash
cd CrisisCall_AI
```

### Step 3: Create a Virtual Environment (Optional)

```bash
python -m venv venv
```

Activate it on Windows:

```powershell
venv\Scripts\activate
```

### Step 4: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 5: Run the Application

The project includes trained model files. After installing the dependencies, run:

```bash
streamlit run app.py
```

The application will open in your browser.

Local application address:

```text
http://localhost:8501
```

### Optional: Train the Models

To train the models again using the dataset:

```bash
python -m modules.train_models
```

**Warning:** Training may replace the existing model files. Back them up before retraining.

### Optional: Evaluate the Models

```bash
python -m modules.evaluate_models
```

### Run Automated Tests

```bash
pytest -v
```

**Current project test result: 104 passed.**

## 11. Security Features

CrisisCall AI includes several security mechanisms:

- Password hashing using PBKDF2-HMAC-SHA256.
- Random password salts.
- Login lockout after repeated failed attempts.
- Role-based access control.
- Protected administrative functionality.
- Database audit logging.
- Input validation for incident records and review submissions.

These features demonstrate security practices for an educational prototype. Additional protections would be required before production deployment.

## 12. Project Limitations

- The dataset contains only 151 records.
- Priority prediction performance is limited.
- Model evaluation uses a relatively small test set.
- Critical indicator detection is based on predefined text indicators.
- Duplicate detection may not identify every similar incident.
- The system does not connect to official emergency dispatch services.
- AI predictions require human verification.

## 13. Future Improvements

Possible future enhancements include:

- Expanding the emergency dataset with high-quality labeled examples.
- Improving priority classification performance.
- Adding multilingual emergency call analysis.
- Integrating speech-to-text for audio emergency calls.
- Developing advanced semantic duplicate detection.
- Adding real-time emergency operator support.
- Introducing secure integrations with authorized emergency services.
- Conducting independent validation before any operational use.

## 14. Testing and Verification

The project includes automated tests for important components, including:

- Authentication.
- Access control.
- Database operations.
- Duplicate detection.
- Information extraction.
- PDF report generation.
- Emergency prediction.
- Text preprocessing.
- Priority engine.

**Latest verified test result: 104 passed.**

The application has also been manually checked for emergency analysis, safety warnings, human review, Admin and Reviewer permissions, incident status updates, and audit logging.

## 15. Project Purpose and Impact

CrisisCall AI demonstrates how Artificial Intelligence and Machine Learning can support the organization and analysis of emergency incident information.

Its main purpose is to assist human operators by transforming unstructured emergency descriptions into organized, reviewable incident records.

The project is an educational demonstration of AI-assisted emergency information processing, not a replacement for emergency professionals.

---

**Project Name:** CrisisCall AI  
**Project Type:** Artificial Intelligence / Machine Learning  
**Application:** Streamlit Web Application  
**Dataset Size:** 151 Records  
**Automated Tests:** 104 Passed  
**Primary Models:** TF-IDF + Logistic Regression

**Important Safety Disclaimer:** This application is an educational prototype. AI predictions and automated indicators must not be used as the sole basis for emergency response, dispatch, or medical decisions.