# AI-Powered Lead Intelligence & Conversion Prediction

A learning/demo web application built with **Flask, Python, scikit-learn, SQLite, HTML, CSS and JavaScript**.

It demonstrates how a digital marketing agency could organize leads, estimate conversion likelihood, prioritize follow-ups and review campaign lead data.

## Features

- Dashboard with total leads, high-potential leads, average predicted conversion probability and source breakdown.
- Add leads through a responsive web form.
- Random Forest classification model predicts a conversion probability.
- High / Medium / Low lead categories.
- Follow-up recommendations based on transparent business rules.
- Individual lead detail pages.
- Export lead records to CSV.
- SQLite database created automatically.
- Six sample leads are inserted on the first run.

## Important data note

The model is trained on **synthetic demonstration data**, not Evoke Solutionz customer records. Its probability scores and performance are for software practice only. They are not validated business predictions. Before any real business use, replace the synthetic training data in `model.py` with properly authorized, representative historical campaign data, define the conversion outcome, evaluate on held-out data, and review for bias and privacy requirements.

The recommendation engine in `insights.py` is rule-based. It does not call a generative AI service. This keeps the project runnable without API keys and avoids sending lead information to a third party.

## Requirements

- Python 3.10 or newer
- Internet connection for the initial package installation

## Setup on Windows (PowerShell)

Open PowerShell in this project folder.

### 1. Create a virtual environment

```powershell
py -m venv .venv
```

### 2. Activate it

```powershell
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, use this command for the current terminal only:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### 4. Start the website

```powershell
python app.py
```

Open **http://127.0.0.1:5000** in your browser.

Stop the server with `Ctrl + C`.

## Project structure

```text
ai_lead_intelligence/
│
├── app.py                 # Flask routes and application
├── database.py            # SQLite database operations and demo data
├── model.py               # Synthetic data generation and Random Forest
├── insights.py            # Follow-up recommendation rules
├── requirements.txt
├── README.md
│
├── templates/
│   ├── base.html
│   ├── dashboard.html
│   ├── leads.html
│   ├── new_lead.html
│   └── lead_detail.html
│
└── static/
    ├── css/style.css
    └── js/main.js
```

## How the prediction works

Input features:
- Industry and lead source
- Approximate budget
- Number of interactions
- Days since last contact
- Pages viewed
- Whether the person requested a callback

The Random Forest model outputs a probability. The demo groups it as:
- **High:** 70% or above
- **Medium:** 40% to below 70%
- **Low:** below 40%

These thresholds are illustrative and should be calibrated using real validation data for a genuine deployment.

## Suggested improvements

1. Import a properly licensed and anonymized historical leads dataset.
2. Compare Logistic Regression, Random Forest and Gradient Boosting.
3. Evaluate precision, recall, F1-score, ROC-AUC and a confusion matrix.
4. Add user authentication and role-based access.
5. Add audit logging and secure configuration before deployment.
6. If adding an LLM assistant, send only the minimum necessary, consented and anonymized data, and keep an API key in an environment variable (never in source code).

## Troubleshooting

- If `python` is not recognized, try `py` instead.
- If packages fail to install, check your internet connection and rerun the install command inside the activated `.venv`.
- If port 5000 is already in use, stop the other app or change the port in the final `app.run()` line.
- To reset demo records, stop the server and delete `leads.db`; it will be recreated on the next run.
