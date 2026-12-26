# OpsFlo AI Developer Intern Assignment

My implementation of the OpsFlo AI Developer technical assessment.

## Selected tasks

- **Task 1: Intelligent Maintenance Agent** - [task-1-maintenance-agent](task-1-maintenance-agent/)
- **Task 4: Retrieval-Based AI Assistant (RAG)** - [task-4-rag-assistant](task-4-rag-assistant/)

## Technologies

Python, Google Gemini API, LangChain, ChromaDB, Pydantic, SQLite, pytest

## Project structure

```
task-1-maintenance-agent/   Complaint classification, JSON output, SQLite storage
task-4-rag-assistant/       Document retrieval and grounded answers
documentation/              Architecture, assumptions, trade-offs, improvements
requirements.txt            Dependencies for both tasks
```

## Setup

Requires Python 3.10+ and a [Gemini API key](https://aistudio.google.com/apikey).
From this folder:

```
python -m venv venv
venv\Scripts\activate          # Windows
source venv/bin/activate       # Mac/Linux
pip install -r requirements.txt
```

In each task folder, copy `.env.example` to `.env` and add your key. Git ignores `.env`.

## Running and testing

```
cd task-1-maintenance-agent    # or task-4-rag-assistant
python main.py
python -m pytest
```

Each task folder's README has all the options and test results.

## Sample inputs and outputs

See `sample_inputs/` and `sample_outputs/` in each task folder.

## Documentation

- [Architecture](documentation/architecture.md)
- [Assumptions](documentation/assumptions.md)
- [Trade-offs](documentation/tradeoffs.md)
- [Production improvements](documentation/production_improvements.md)
