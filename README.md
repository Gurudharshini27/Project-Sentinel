# PROJECT SENTINEL
### AI-Powered DevOps Monitoring and Smart Recovery System

## About the Project
Project Sentinel is a monitoring dashboard designed to monitor system performance, detect anomalies, analyze incidents, and recommend recovery actions.

It combines a Streamlit dashboard with a FastAPI backend and SQLite database.

## Features
- Real-time laptop CPU, memory, and disk monitoring
- System failure simulation
- Anomaly detection
- AI-powered incident analysis using Gemini when API access is available
- Local rule-based analysis as a fallback
- Smart recovery plan recommendations
- Human approval recording
- Recovery verification
- Incident history stored in SQLite
- Automated backend testing
- Code coverage reporting

## Technologies Used
- Python
- Streamlit
- FastAPI
- Gemini API
- SQLite
- Pandas
- Psutil
- Pytest

## Project Structure
```text
Project-Sentinel/
├── backend/
│   ├── main.py
│   ├── anomaly_detector.py
│   └── recovery_manager.py
├── dashboard/
│   ├── app.py
│   ├── api_client.py
│   └── ai_analyzer.py
├── tests/
│   ├── test_api.py
│   └── test_sentinel.py
├── system_monitor.py
├── requirements.txt
├── README.md
└── .env
```

## Installation

Install the dependencies:

```bash
py -m pip install -r requirements.txt
```

## Running the Backend

```bash
py -m uvicorn backend.main:app --reload
```

Backend documentation:

http://127.0.0.1:8000/docs

## Running the Dashboard

Open another terminal and run:

```bash
py -m streamlit run dashboard/app.py
```

## Running Automated Tests

```bash
py -m pytest tests/ -v
```

## Generating Code Coverage

```bash
py -m pytest tests/ --cov=backend --cov-report=html
```

Open the HTML report:

```bash
start htmlcov/index.html
```

## Safety Note
Recovery recommendations require human approval. The approval endpoint records approval but does not execute operating-system recovery commands. The healing endpoint is a simulated recovery operation.

## Project Status
The project includes a working monitoring dashboard, backend API, anomaly detection, recovery recommendation workflow, incident history, and automated tests.