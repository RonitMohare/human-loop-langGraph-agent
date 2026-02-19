# Human-in-the-Loop AI Agent (LangGraph + Gemini)

This project implements a Human-in-the-Loop AI agent using:

- LangGraph
- Google Gemini
- Streamlit

## Features

- Task planning using Gemini
- Human approval step
- Execution after approval
- Simple Streamlit UI

## How to Run

1. Clone the repo:
   git clone https://github.com/RonitMohare/human-loop-langGraph-agent.git

2. Create virtual environment:
   python -m venv venv

3. Activate venv:
   venv\Scripts\activate

4. Install dependencies:
   pip install -r requirements.txt

5. Add your Gemini API key in `.env`

6. Run:
   streamlit run app.py
