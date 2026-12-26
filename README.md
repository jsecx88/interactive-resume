# Interactive Resume

A living resume that visitors can ask questions about through their own AI account — no account creation, no API keys, no login.

https://resume.almasin.work

## How it works

1. Visitor opens the page in their browser
2. They open it in an AI chat client (ChatGPT, Gemini, etc.)
3. They type a question about the resume
4. TensorPass AI Connect sends the question to this server via MCP (Model Context Protocol)
5. The server has built-in "tools" that search the resume data
6. Answers come back with real facts, no guessing

The resume is not just static text. It is an MCP server that exposes tools any AI chat client can call.

## Available Tools

Each tool is read-only, so the AI can only search and display data, never modify it.

| Tool | Description |
|------|-------------|
| get_profile | Returns name, headline, contact, summary, and skills |
| search_experience | Searches job history by keyword |
| search_projects | Searches projects by name, description, or technology |
| get_education | Returns certifications and awards |
| match_job | Compares a job posting against the resume, listing matched and missing skills |

## Architecture

```
Visitor Browser
      |
      | MCP over HTTP
      v
resume.almasin.work
   |
   +-- Docker container
   |    |
   |    +-- Python MCP server (app.py)
   |    |    |-- get_profile, search_experience, search_projects
   |    |    |-- get_education, match_job
   |    |    |-- Rate limiter, host validation
   |    |
   |    +-- Data file (resume.json)
   |         ^ All resume content lives here
   |         ^ Server reads fresh on every call
   |
   +-- Static files (HTML/CSS/JS)
   |    +-- index.html (resume page layout)
   |    +-- style.css (clean responsive design, dark mode)
   |    +-- app.js (renders page from resume.json + sets up chat)
   |
   +-- TensorPass AI Connect
        +-- Client-side web component
        +-- Loads from CDN, no server-side deps
```

## Key Features

- **No login required** -- visitors use their own AI account
- **No API keys needed** -- the AI client handles authentication
- **Read-only tools** -- AI models know they cannot modify data
- **Rate limited** -- 60 tool requests per visitor per minute
- **Recruiter Mode** -- toggles the AI to assess candidates instead of answering questions
- **Instant updates** -- edit resume.json and changes appear immediately

## Project Structure

```
resume/
  data/
    resume.json         # All resume content in one file
  static/
    index.html          # Resume page
    style.css           # Styling (light + dark mode)
    app.js              # Frontend logic
  app.py                # Python MCP server
  tools.py              # Functions that read/search resume.json
  docker-compose.yml    # Docker setup
  Dockerfile            # Production image
  requirements.txt      # Python dependencies
```

## Running Locally

```bash
cd resume
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
# Open http://127.0.0.1:8000
```

## Running with Docker

```bash
docker compose up --build
# Listens on 127.0.0.1:8092
```

## Updating the Resume

Just edit data/resume.json. The server reads it on every request, so changes appear instantly without restart.

## Security

- Runs as non-root user
- Docker container is read-only filesystem
- All Linux capabilities dropped
- Rate limiting and host validation on MCP endpoint

## Built With

- Python 3.13, MCP, Starlette, Uvicorn
- TensorPass AI Connect (client-side web component)
- Docker, Docker Compose

## About This Project

This project was built with the help of AI, but every piece was carefully reviewed and tested
to make sure it works as intended. The AI assisted with writing code, structure, and suggestions —
all logic, security decisions, and final results were verified by hand.
