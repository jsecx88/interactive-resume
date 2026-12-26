"""Web server: serves the resume page and the MCP tools the chat calls."""

import os
import time
from collections import defaultdict, deque
from pathlib import Path
from typing import Annotated

import uvicorn
from mcp.server import MCPServer
from mcp.server.transport_security import TransportSecuritySettings
from mcp.types import ToolAnnotations
from pydantic import Field
from starlette.requests import Request
from starlette.responses import FileResponse, JSONResponse, PlainTextResponse

import tools

STATIC_DIR = Path(__file__).parent / "static"

# Settings come from environment variables so the same code runs locally and online.
HOST = os.environ.get("HOST", "127.0.0.1")
PORT = int(os.environ.get("PORT", "8000"))
DOMAIN = os.environ.get("DOMAIN", "")  # for example: resume.example.com
SITE_KEY = os.environ.get("TENSORPASS_SITE_KEY", "")
RATE_LIMIT = 60  # tool requests per visitor per minute

mcp = MCPServer("resume")

READ_ONLY = ToolAnnotations(read_only_hint=True, open_world_hint=False)
Keyword = Annotated[str, Field(max_length=100, description="Word to search for. Leave empty to list everything.")]


@mcp.tool(annotations=READ_ONLY)
def get_profile() -> dict:
    """Get the candidate's name, headline, contact details, summary and skills. Call this first for general questions."""
    return tools.get_profile()


@mcp.tool(annotations=READ_ONLY)
def search_experience(keyword: Keyword = "") -> list[dict]:
    """Search the candidate's work history. Use for questions about jobs, duties or dates."""
    return tools.search_experience(keyword)


@mcp.tool(annotations=READ_ONLY)
def search_projects(keyword: Keyword = "") -> list[dict]:
    """Search the candidate's projects by name, description or technology."""
    return tools.search_projects(keyword)


@mcp.tool(annotations=READ_ONLY)
def get_education() -> list[dict]:
    """Get the candidate's certifications and awards."""
    return tools.get_education()


@mcp.tool(annotations=READ_ONLY)
def match_job(
    job_description: Annotated[str, Field(max_length=8000, description="The full text of the job posting.")],
) -> dict:
    """Compare a job posting with the resume. Use when the visitor shares a job description.

    Returns which listed skills the posting names, plus the experience, projects and
    education needed to judge the rest of the requirements.
    """
    return {
        "skills": tools.match_skills(job_description),
        "experience": tools.get_experience(),
        "projects": tools.search_projects(),
        "education": tools.get_education(),
    }


@mcp.custom_route("/", methods=["GET"])
async def home(request: Request):
    return FileResponse(STATIC_DIR / "index.html")


@mcp.custom_route("/static/{name}", methods=["GET"])
async def static_file(request: Request):
    # Only these two files can be downloaded.
    name = request.path_params["name"]
    if name not in ("style.css", "app.js"):
        return PlainTextResponse("Not found", status_code=404)
    return FileResponse(STATIC_DIR / name)


@mcp.custom_route("/api/resume", methods=["GET"])
async def resume_data(request: Request):
    return JSONResponse(tools.load_resume())


@mcp.custom_route("/api/config", methods=["GET"])
async def config(request: Request):
    return JSONResponse({"siteKey": SITE_KEY})


class RateLimit:
    """Refuse visitors who send too many tool requests in one minute."""

    def __init__(self, app):
        self.app = app
        self.hits = defaultdict(deque)

    async def __call__(self, scope, receive, send):
        if scope["type"] == "http" and scope["path"] == "/mcp":
            visitor = scope["client"][0] if scope.get("client") else "unknown"
            now = time.monotonic()
            recent = self.hits[visitor]
            while recent and now - recent[0] > 60:
                recent.popleft()
            if len(recent) >= RATE_LIMIT:
                response = PlainTextResponse("Too many requests", status_code=429)
                return await response(scope, receive, send)
            recent.append(now)
        await self.app(scope, receive, send)


def create_app():
    # The server rejects unknown Host and Origin headers, so list the ones we expect.
    hosts = ["127.0.0.1:*", "localhost:*"]
    origins = ["http://127.0.0.1:*", "http://localhost:*"]
    if DOMAIN:
        hosts.append(DOMAIN)
        origins.append(f"https://{DOMAIN}")

    web_app = mcp.streamable_http_app(
        stateless_http=True,
        json_response=True,
        max_request_body_size=64 * 1024,
        transport_security=TransportSecuritySettings(allowed_hosts=hosts, allowed_origins=origins),
    )
    return RateLimit(web_app)


if __name__ == "__main__":
    uvicorn.run(create_app(), host=HOST, port=PORT)
