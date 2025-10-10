import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain.agents import initialize_agent, Tool

load_dotenv()


def read_logs(query: str, n: int = 500) -> str:
    path = "/var/log/syslog"
    if ".log" in query:
        parts = query.split()
        log_paths = [p for p in parts if p.endswith(".log")]
        if log_paths:
            path = log_paths[0]

    try:
        with open(path, "r") as f:
            lines = f.readlines()
        return f"Last {n} lines from {path}:\n" + "".join(lines[-n:])
    except Exception as e:
        return f"Error reading {path}: {e}"


# Search by keyword
def search_logs(query: str, n: int = 500) -> str:
    path = "/var/log/syslog"
    if ".log" in query:
        parts = query.split()
        log_paths = [p for p in parts if p.endswith(".log")]
        if log_paths:
            path = log_paths[0]

    words = query.split()
    keywords = [w for w in words if not w.endswith(".log")]
    keyword = keywords[-1] if keywords else "error"

    try:
        with open(path, "r") as f:
            lines = f.readlines()
        matches = [l for l in lines[-n:] if keyword.lower() in l.lower()]
        if not matches:
            return f"'{keyword}' not found in {path}."
        return f"Matches for '{keyword}' in {path}:\n" + "".join(matches)
    except Exception as e:
        return f"Error searching in {path}: {e}"


# Log summarization (reads file and uses LLM)
def summarize_logs(file_path: str) -> str:
    try:
        # If path doesn't contain .log, add it
        if not file_path.endswith('.log'):
            file_path = file_path + '.log' if '.' not in file_path else file_path

        # Read file
        with open(file_path, "r", encoding='utf-8') as f:
            log_content = f.read()

        # Limit size for LLM (take last 3000 characters)
        if len(log_content) > 3000:
            log_content = "...[beginning truncated]...\n" + log_content[-3000:]

        llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)
        prompt = f"""
        Here is the content of log file {file_path}:
        {log_content}

        Please analyze this log file and provide a structured report with the following format:

        **Summary:**
        - Number of errors: [count]
        - Number of warnings: [count]
        - Main problem: [brief description]

        **Failed Modules:**
        [For each failed module, create a bullet point starting with "- "]

        **Explanation:**
        [Brief explanation of what happened]

        Make sure to list each failed module as a separate bullet point using "- " at the beginning of each line.
        """
        response = llm.invoke(prompt)
        return response.content

    except FileNotFoundError:
        return f"File {file_path} not found. Check the file path."
    except Exception as e:
        return f"Error reading file {file_path}: {e}"


tools = [
    Tool(
        name="ReadLogs",
        func=lambda q: read_logs(q, 500),
        description="Reads the last lines from the specified log file"
    ),
    Tool(
        name="SearchLogs",
        func=lambda q: search_logs(q, 500),
        description="Searches for a keyword in the specified log. Format: 'find timeout in /var/log/syslog'"
    ),
    Tool(
        name="SummarizeLogs",
        func=lambda q: summarize_logs(q),
        description="Reads the specified log file and creates a brief report (errors, warnings, explanation). "
                    "Takes file path, for example: ./test.log"
    )
]

# ===== LLM and agent =====
llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)

agent = initialize_agent(
    tools,
    llm,
    agent="zero-shot-react-description",
    verbose=True
)

# ===== Example =====
print(agent.invoke("as a devops engineer Read ./test.log and create a brief report on errors and warnings"))