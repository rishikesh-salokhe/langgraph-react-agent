# Toolmate: Your Everyday AI Sidekick

Toolmate is a chat app with 25 built-in tools. You ask in plain language and the AI agent picks the right tool, so you can move from currency to code to web search without opening a new window or switching modes.

- **Frontend:** Next.js 16 (React 19, Tailwind CSS 4), in `frontend/`
- **Backend:** FastAPI with a LangGraph ReAct agent (GPT-4o-mini), in `backend/`

**Live demo:** [langgraph-react-agent-phi.vercel.app](https://langgraph-react-agent-phi.vercel.app) — an access code is required (available on request). The backend runs on Google Cloud Run and sleeps when idle, so the first request can take a few seconds.

---

## How it works

```
Browser (Next.js)  ──POST /agent──▶  FastAPI  ──▶  LangGraph ReAct agent
   chat + result cards                guard()          │  decides: answer, or call a tool
                                (access code, limits)  ▼
                                                   25 tools ──▶ results back to the agent
```

1. The page sends your message and a conversation ID (`thread_id`) to `POST /agent`.
2. `guard()` applies the per-visitor limit, the optional access code and the daily limit.
3. The agent (`backend/agent.py`) loops: the model either answers or calls one or more tools, then reads the results.
4. The reply contains `response` (the answer text) and `tool_calls` (tool, input, output) **for this question only**.
5. The page renders the answer as Markdown and each tool call as a result card.

The conversation is remembered per `thread_id` (in memory), so follow-up questions work across tools.

---

## Project structure

```
backend/
  main.py            API, CORS, request validation
  agent.py           LangGraph agent and system prompt
  limits.py          Access code, per-minute and daily limits
  tools/             The 25 tools, grouped by module
frontend/app/
  page.tsx           Chat page, sidebar, input
  Markdown.tsx       Renders answers (bold, lists, links, tables, math)
  ToolResult.tsx     One result card per tool
  SourceWarning.tsx  Warning under links from unverified sites
```

---

## The 25 tools

| Category | Tools |
|---|---|
| Search & Knowledge | Web Search (Tavily), Wikipedia, ArXiv Papers, Dictionary, Stack Overflow |
| Math & Finance | Calculator, Statistics, Percentage, Loan EMI |
| Converters | Unit Converter, Currency Converter |
| Dev Tools | Python Executor, JSON Formatter, Regex Tester, Base64, Hash Generator |
| Date & Time | Current DateTime, Date Calculator, Countdown Timer, Timezone Converter |
| Web & Network | Webpage Reader, IP Lookup |
| Utility | Random Generator, Password Checker, Word Counter |

The sidebar list lives in `TOOL_CATEGORIES` in `frontend/app/page.tsx`. When you add a tool in `backend/tools/__init__.py`, add it there too; the "25" in the interface is counted from that list.

---

## Running it locally

**Backend** (Python 3.10+):

```bash
cd backend
pip install -r requirements.txt
# backend/.env needs OPENAI_API_KEY and TAVILY_API_KEY
uvicorn main:app --reload --port 8000
```

**Frontend:**

```bash
cd frontend
npm install
# frontend/.env needs NEXT_PUBLIC_API_URL=http://localhost:8000
npm run dev          # http://localhost:3000
```

The Python Executor is off by default. To use it on your own machine, add `ENABLE_PYTHON_TOOL=true` to `backend/.env`.

---

## Configuration

| Variable | Where | Default | Purpose |
|---|---|---|---|
| `OPENAI_API_KEY` | backend | none | Model access |
| `TAVILY_API_KEY` | backend | none | Web search |
| `NEXT_PUBLIC_API_URL` | frontend | `http://localhost:8000` | Where the page finds the backend |
| `ALLOWED_ORIGINS` | backend | `localhost:3000`, `127.0.0.1:3000` | Websites allowed to call the API (comma-separated) |
| `ACCESS_CODE` | backend | empty (no code asked) | Shared code visitors must enter |
| `RATE_LIMIT_PER_MINUTE` | backend | 20 | Requests per visitor per minute |
| `DAILY_REQUEST_LIMIT` | backend | 500 | Requests per day, all visitors together |
| `ENABLE_PYTHON_TOOL` | backend | off | Turns on the Python Executor |

---

## Changes made

### Interface
- **Tools sidebar:** replaced the small 🧰 icon with a labelled gradient button, "Explore 25 Tools", placed at the top left of the chat body.
- **Clickable tool badges:** clicking a badge puts an example prompt in the message box for you to edit. A note above the box explains it is only an example of the format.
- **Duplicate tools removed:** Currency Converter, Timezone Converter, Base64 and Hash Generator each appear once. The tool count is calculated from the list and matches the backend (25).
- **Welcome screen:** removed the 10 example cards; now shows "Switch topics, not windows. All 25 tools, right where you are."
- **Branding:** renamed to **Toolmate: Your Everyday AI Sidekick**. The header no longer shows "LangGraph ReAct Agent" or "GPT-4o-mini", and the browser tab title was updated.

### Answers and results
- **Markdown rendering:** answers show real bold text, lists, links and tables instead of raw `**` and `[text](url)`. LaTeX such as `\(…\)` is rendered as math.
- **Result cards:** each tool has its own layout. Calculations are a large card, loan, statistics and IP results are tiles, passwords get a strength bar, hash, Base64, JSON and code output have a Copy button, and search results are link cards. Web search, Wikipedia and Webpage Reader results start collapsed.
- **Unverified sources:** links to social sites (Instagram, Reddit, YouTube, X and similar) get a warning underneath. Search itself is not restricted.
- **System prompt:** asks the agent for clean Markdown with no LaTeX.

### Bug fixes
- **Next.js build error:** `crypto.randomUUID()` ran during server rendering; the conversation ID is now created after the page loads.
- **Old tools in new answers:** the backend returned every tool call in the conversation; it now returns only the current question's.
- **Failed requests:** the page now shows a clear message for 401 and 429 responses instead of breaking.
- **Timezones on Windows:** added `tzdata` to `requirements.txt`.

### Security
- **Calculator:** no longer uses `eval`. It parses the expression and allows only numbers, operators and math functions, with limits on very large values.
- **Python Executor:** off unless `ENABLE_PYTHON_TOOL=true`, because Python code cannot be safely sandboxed in-process.
- **CORS:** was open to every website; now limited to `ALLOWED_ORIGINS`.
- **Access code:** optional shared code, entered on the page when the server requires it.
- **Request limits:** per-visitor per-minute limit and a daily limit across all visitors. Messages are capped at 4,000 characters.
- **Webpage Reader:** blocks private and local addresses, checks every redirect, allows only http and https, and caps the download at about 2 MB.

---

## Before putting it online

1. Set `ACCESS_CODE`, and `ALLOWED_ORIGINS` to your frontend's address. Use HTTPS.
2. Leave `ENABLE_PYTHON_TOOL` unset on the server.
3. Set a monthly usage limit or alert in your OpenAI and Tavily accounts.
4. If your host runs behind a proxy, check that visitors' real addresses reach the app; otherwise they share one per-minute limit.

## Known limits

- Limits and conversation memory are kept in memory: a restart clears them, and several server processes would each have their own.
- On Cloud Run the app sees requests from Google's proxy, not each visitor's own address, so the per-minute limit is effectively shared by all visitors. Reading the forwarded address in `limits.py` would fix this.
- The Webpage Reader address check can be bypassed by a specially configured domain that changes address mid-request. Block private network access at the host if the server holds anything sensitive.
- The backend status message and API title still say "LangGraph ReAct (gpt-4o-mini)".
- Tools that call outside services (Currency, Dictionary, Stack Overflow, ArXiv, IP Lookup, Wikipedia, Webpage Reader) depend on those services being available.
