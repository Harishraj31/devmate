import json
import sqlite3
import urllib.error
import urllib.request
from contextlib import closing
from pathlib import Path

MODEL = "qwen2.5:3b"
URL = "http://localhost:11434/api/chat"
DB = Path(__file__).with_name("tasks.db")


def run(sql, params=()):
    with closing(sqlite3.connect(DB)) as con, con:
        cur = con.execute(sql, params)
        return cur.fetchall(), cur.rowcount


def add_task(title):
    run("INSERT INTO tasks (title) VALUES (?)", (title,))
    return f"Added: {title}"


def list_tasks():
    rows, _ = run("SELECT id, title, done FROM tasks ORDER BY id")
    lines = [f"{i}. [{'x' if done else ' '}] {title}" for i, title, done in rows]
    return "\n".join(lines) or "No tasks yet."


def complete_task(task_id):
    _, changed = run("UPDATE tasks SET done = 1 WHERE id = ?", (int(task_id),))
    return f"Task {task_id} done." if changed else f"No task with id {task_id}."


def tool(name, description, **props):
    return {"type": "function", "function": {
        "name": name, "description": description,
        "parameters": {"type": "object", "required": list(props),
                       "properties": {k: {"type": v} for k, v in props.items()}}}}


FUNCTIONS = {"add_task": add_task, "list_tasks": list_tasks,
             "complete_task": complete_task}
TOOLS = [
    tool("add_task", "Add a new task to the to-do list.", title="string"),
    tool("list_tasks", "List all tasks with id numbers and status."),
    tool("complete_task", "Mark a task as done by id number.", task_id="integer"),
]


from organiser import organise_folder

FUNCTIONS["organise_folder"] = organise_folder
TOOLS.append(tool("organise_folder", "Sort the files in the sandbox folder by file type."))

from scraper import read_webpage

FUNCTIONS["read_webpage"] = read_webpage
TOOLS.append(tool("read_webpage", "Read the text of a web page from its URL.", url="string"))

from analyser import analyse_csv

FUNCTIONS["analyse_csv"] = analyse_csv
TOOLS.append(tool("analyse_csv", "Summarise a CSV file in the sandbox folder.", filename="string"))

from pdfqa import search_pdf

FUNCTIONS["search_pdf"] = search_pdf
TOOLS.append(tool("search_pdf", "Find passages in a sandbox PDF to answer a question.",
                  filename="string", question="string"))

from matcher import match_resume

FUNCTIONS["match_resume"] = match_resume
TOOLS.append(tool("match_resume", "Compare a resume .txt file with a job description .txt file.",
                  resume_file="string", job_file="string"))

from reviewer import review_code

FUNCTIONS["review_code"] = review_code
TOOLS.append(tool("review_code", "Check a Python file in the sandbox folder for problems.", filename="string"))

from drafter import save_draft

FUNCTIONS["save_draft"] = save_draft
TOOLS.append(tool("save_draft", "Write an email and save it as a draft. It is not sent.",
                  to="string", subject="string", body="string"))

def chat(messages):
    body = json.dumps({"model": MODEL, "messages": messages, "tools": TOOLS,
                       "stream": False, "options": {"temperature": 0}}).encode()
    req = urllib.request.Request(URL, body, {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=600) as res:
        return json.load(res)["message"]


def ask(messages):
    for _ in range(5):
        reply = chat(messages)
        messages.append(reply)
        calls = reply.get("tool_calls")
        if not calls:
            return reply.get("content", "")
        for call in calls:
            name = call["function"]["name"]
            try:
                result = FUNCTIONS[name](**call["function"].get("arguments", {}))
            except (KeyError, TypeError, ValueError) as error:
                result = f"Tool error: {error}"
            print(f"  [{name}] {result}")
            messages.append({"role": "tool", "tool_name": name, "content": result})
    return "I stopped after too many tool calls."


CHANGES = ("add_task", "complete_task", "organise_folder", "save_draft")


def with_approval(name, func):
    def wrapper(**args):
        if input(f"  Allow {name} {args}? [y/n]: ").strip().lower() != "y":
            return "The user said no. Nothing was changed."
        return func(**args)
    return wrapper


for name in CHANGES:
    FUNCTIONS[name] = with_approval(name, FUNCTIONS[name])

def main():
    run("CREATE TABLE IF NOT EXISTS tasks "
        "(id INTEGER PRIMARY KEY, title TEXT NOT NULL, done INTEGER DEFAULT 0)")
    messages = [{"role": "system",
                 "content": "You are DevMate. Always call the matching tool for tasks, files, web pages and CSV data, then report the result."}]
    print("DevMate is ready. Type 'exit' to quit.")
    while True:
        text = input("You: ").strip()
        if text.lower() == "exit":
            break
        if not text:
            continue
        messages.append({"role": "user", "content": text})
        try:
            print("DevMate:", ask(messages))
        except urllib.error.HTTPError as error:
            print("Ollama error:", error.read().decode())
        except urllib.error.URLError:
            print("Cannot reach Ollama. Install it and make sure it is running.")


if __name__ == "__main__":
    main()









