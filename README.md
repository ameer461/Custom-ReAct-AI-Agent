# Custom ReAct AI Agent

A custom-built AI agent implementing the **ReAct (Reasoning + Acting)** approach using Python. The agent analyzes user queries, selects appropriate tools, observes their results, and generates a final response.

## Features

- **ReAct Architecture:** Thought → Action → Observation → Final Answer.
- **Math Tool:** Performs addition, subtraction, multiplication, and division.
- **API Tool:** Retrieves information from the Python GitHub repository.
- **Reflection Mechanism:** Analyzes tool failures and attempts corrections with bounded retries.
- **Gemini Integration:** Uses Gemini through direct REST API requests.
- **Web Interface:** Allows users to submit queries and receive final answers in the browser.
- **Terminal Execution Trace:** Displays the agent's thoughts, actions, observations, and tool results in the terminal.

## Technologies Used

- Python
- HTML
- CSS
- JavaScript
- Gemini REST API
- GitHub REST API
- Python Standard Library

## Project Structure

```text
Custom-ReAct-AI-Agent/
│
├── agent.py
├── llm.py
├── main.py
├── reflection.py
├── server.py
├── tools.py
├── .gitignore
│
├── static/
│   ├── script.js
│   └── style.css
│
└── templates/
    └── index.html
```

## Installation

### 1. Clone the Repository

```bash
git clone https://github.com/ameer461/Custom-ReAct-AI-Agent.git
```

### 2. Open the Project Directory

```bash
cd Custom-ReAct-AI-Agent
```

### 3. Create a Virtual Environment

```bash
python -m venv venv
```

### 4. Activate the Virtual Environment

**Windows PowerShell:**

```powershell
.\venv\Scripts\Activate.ps1
```

### 5. Install Dependencies

The project uses Python's standard library for its core functionality. Configure any required API credentials before running the application.

### 6. Configure Environment Variables

Create a `.env` file in the project root and add your Gemini API key using the environment variable expected by `llm.py`.

**Important:** Never upload your `.env` file or expose your API key publicly.

## Run the Project

Start the web server:

```bash
python server.py
```

Open the application in your browser:

```text
http://127.0.0.1:8000
```

## How It Works

1. **Thought:** The agent analyzes the user's query.
2. **Action:** It selects an appropriate tool.
3. **Observation:** It receives and evaluates the tool result.
4. **Reflection:** If a tool fails, the agent analyzes the error and may retry.
5. **Final Answer:** The agent returns the final response to the user.

## Example Queries

```text
Calculate 25 multiplied by 4.
```

```text
Get information about the Python GitHub repository.
```

## Security

- API credentials are stored locally in `.env`.
- `.env` and virtual environment directories are excluded through `.gitignore`.
- Never commit API keys or other sensitive credentials.

## Author

**Ameer Hamza**

GitHub: [@ameer461](https://github.com/ameer461)

---

*Built as a custom implementation of a ReAct-based AI agent using Python.*