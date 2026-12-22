# DevMate

A local AI assistant written in Python. It uses an Ollama model (qwen2.5:3b)
to pick the right Python function for a plain English request.

## Features
1. Task manager (SQLite)
2. File organiser
3. Web page reader
4. CSV analyser
5. PDF question answering (keyword search)
6. Resume and job skill matcher
7. Python code reviewer
8. Email drafter (saves drafts, never sends)

## Run on Windows
1. Install Python and Ollama
2. ollama pull qwen2.5:3b
3. python -m venv venv
4. .\venv\Scripts\python.exe -m pip install -r requirements.txt
5. .\venv\Scripts\python.exe agent.py
