# EHR Summary & Verification Agent

A full-stack healthcare AI agent that uses MIMIC-IV and MIMIC-IV Notes data to generate patient/admission summaries and verify whether the generated claims are supported by retrieved EHR evidence.

The system uses a FastAPI backend, PostgreSQL database, RAG-based evidence retrieval, FAISS vector search, Ollama LLM, and a React frontend.

---

## Overview

This project allows a user to:

- Search and select a patient from MIMIC-IV data
- View patient overview and hospital admissions
- Ask clinical questions about a patient or admission
- Generate an evidence-based clinical summary
- Extract claims from the generated summary
- Verify each claim against retrieved patient evidence
- View supporting evidence and verification status in the frontend

---

## Dataset

This project uses:

* **MIMIC-IV** for structured hospital data such as patients, admissions, labs, medications, ICU stays, and outcomes
* **MIMIC-IV Notes** for clinical text such as discharge notes and radiology reports

A custom schema called `mimic_long` is used to organize the data into a patient-centered timeline.

Main tables/views:

```text
mimic_long.patient_index_full
mimic_long.longitudinal_events_readable
mimic_long.patient_record
mimic_long.patient_timeline
```

---

## System Workflow

```text
User selects patient
        ↓
Backend loads patient overview and admissions
        ↓
User asks a clinical question
        ↓
Backend retrieves relevant patient evidence
        ↓
Evidence is converted into embeddings
        ↓
FAISS searches for the most relevant chunks
        ↓
LLM generates an evidence-based summary
        ↓
Summary is split into claims
        ↓
Each claim is checked against evidence
        ↓
Frontend displays summary, evidence, and verification results
```

---

## Tech Stack

### Backend

* Python
* FastAPI
* PostgreSQL
* SQLAlchemy
* FAISS
* Sentence Transformers
* Ollama
* Llama 3.1 8B

### Frontend

* React
* Vite
* Axios
* CSS

---

## Project Structure

```text
EHR_Krith/
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── config.py
│   │   ├── database.py
│   │   ├── routes/
│   │   ├── services/
│   │   └── models/
│   ├── requirements.txt
│   └── .env
│
├── frontend/
│   ├── src/
│   │   ├── api/
│   │   ├── components/
│   │   ├── utils/
│   │   ├── App.jsx
│   │   └── App.css
│   ├── package.json
│   └── .env
│
└── venv/
```

---

## Backend Setup

Go to the project root:

```bash
cd ~/file_name
```

Create and activate a virtual environment:

```bash
python3 -m venv venv
source venv/bin/activate
```

Install backend dependencies:

```bash
cd backend
pip install -r requirements.txt
```

Create a backend `.env` file:

```bash
touch .env
```

Example `.env`:

```env
DATABASE_URL=postgresql://mimic:YOUR_PASSWORD@127.0.0.1:5432/mimiciv

LONGITUDINAL_SCHEMA=mimic_long
LONGITUDINAL_EVENTS_READABLE_VIEW=longitudinal_events_readable
PATIENT_INDEX_VIEW=patient_index_full
PATIENT_RECORD_VIEW=patient_record
PATIENT_TIMELINE_VIEW=patient_timeline

MIMIC_HOSP_SCHEMA=mimiciv_hosp

EMBEDDING_MODEL_NAME=sentence-transformers/all-MiniLM-L6-v2
EMBEDDING_DEVICE=auto
EMBEDDING_BATCH_SIZE=32

LLM_PROVIDER=ollama
OLLAMA_BASE_URL=http://127.0.0.1:11434
OLLAMA_MODEL=llama3.1:8b
```

Start the backend:

```bash
cd ~/file_name/backend
source ../venv/bin/activate
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --no-access-log
```

Test the backend:

```bash
curl http://127.0.0.1:8000/health
```

Expected response:

```json
{
  "status": "ok",
  "message": "EHR AI Agent backend is running"
}
```

---

## Ollama Setup

Check installed models:

```bash
ollama list
```

If Llama 3.1 8B is not installed:

```bash
ollama pull llama3.1:8b
```

Test the model:

```bash
ollama run llama3.1:8b
```

---

## Frontend Setup

Go to the frontend folder:

```bash
cd ~/file_name/frontend
```

Install frontend dependencies:

```bash
npm install
```

Create frontend `.env`:

```env
VITE_API_BASE_URL=http://127.0.0.1:8000
```

Build and run frontend:

```bash
npm run build
npm run preview -- --host 127.0.0.1 --port 5173
```

Open the app:

```text
http://127.0.0.1:5173

---

## Main APIs

### Health

```text
GET /health
GET /health/db
GET /health/embedding
GET /health/llm
```

### Patients

```text
GET /patients
GET /patients/{subject_id}
GET /patients/{subject_id}/admissions
GET /patients/{subject_id}/timeline
GET /patients/{subject_id}/events
```

### RAG Search

```text
POST /rag/patients/{subject_id}/search
POST /rag/patients/{subject_id}/admissions/{hadm_id}/search
```

### Summary

```text
POST /summary/patients/{subject_id}
POST /summary/patients/{subject_id}/admissions/{hadm_id}
```

### Verification

```text
POST /verify/extract-claims
POST /verify/patients/{subject_id}/claim
POST /verify/patients/{subject_id}/claims
POST /verify/patients/{subject_id}/summary
```

### Summary + Verification

```text
POST /summary-verify/patients/{subject_id}
POST /summary-verify/patients/{subject_id}/admissions/{hadm_id}
```

---

## Data access and privacy

No patient data is included in this repository. MIMIC-IV and MIMIC-IV Notes are credentialed datasets: to run the project you must complete PhysioNet credentialing, sign the MIMIC data use agreement, download the data yourself and load it into PostgreSQL. Do not commit patient records, extracted notes, embeddings or FAISS indexes built from MIMIC to a public repository.

Copy `backend/.env.example` to `backend/.env` and `frontend/.env.example` to `frontend/.env`, then fill in your own database settings.

## Team

Built as a team project for CS 49000-006: AI Agents at Purdue University Northwest by Krithika Manjunath and Tahera Begum.

