#!/usr/bin/env python3
"""One-time generator for data/categories.json (kept in the repo for provenance).

The produced JSON is the source of truth and is edited by hand from then on.
Run: python3 scripts/build_taxonomy.py
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "categories.json"

GROUPS = [
    {
        "id": "artificial-intelligence",
        "name": "Artificial Intelligence",
        "blurb": "AI assistants, agents, generators, local models and the infrastructure around them.",
        "children": [
            ("ai-assistants", "AI Assistants", ["chatbot", "chat assistant", "copilot"], "General-purpose chat assistants and copilots."),
            ("ai-agents", "AI Agents", ["autonomous agents", "agentic"], "Tools that plan and execute multi-step tasks."),
            ("ai-writing", "AI Writing Tools", ["writing assistants", "copywriting ai"], "Drafting, editing and rewriting assistants."),
            ("ai-image", "AI Image Tools", ["image generation", "text to image"], "Image generation, editing and upscaling."),
            ("ai-video", "AI Video Tools", ["video generation", "text to video"], "Video generation, editing and lip-sync."),
            ("ai-audio", "AI Audio Tools", ["speech to text", "text to speech", "tts", "stt"], "Speech recognition, synthesis and audio cleanup."),
            ("local-ai", "Local AI", ["offline ai", "on-device ai", "local llm"], "Models and runtimes that work on your own machine."),
            ("llm-infrastructure", "LLM Infrastructure", ["llm serving", "inference server", "llm ops"], "Serving, routing, caching and evaluating models."),
            ("rag-tools", "RAG Tools", ["retrieval augmented generation", "vector search", "embeddings"], "Retrieval pipelines, embedding stores and RAG frameworks."),
            ("ai-automation", "AI Automation", ["workflow ai", "ai workflows"], "Workflow builders that call models as a step."),
            ("ai-coding", "AI Coding Tools", ["coding assistant", "code generation", "ai ide"], "Code completion, review and generation."),
        ],
    },
    {
        "id": "developer-tools",
        "name": "Developer Tools",
        "blurb": "Everything used to write, test, debug, ship and document software.",
        "children": [
            ("api-testing", "API Testing", ["http client", "rest client", "api client"], "Clients and suites for exercising HTTP APIs."),
            ("api-development", "API Development", ["api framework", "openapi", "rest framework"], "Frameworks, gateways and schema tooling for building APIs."),
            ("code-editors", "Code Editors", ["text editor", "editor"], "Lightweight and extendable editors."),
            ("ides", "IDEs", ["integrated development environment"], "Full development environments."),
            ("cli-tools", "CLI Tools", ["command line", "terminal", "shell"], "Terminal utilities and command-line applications."),
            ("sdks", "SDKs and Libraries", ["library", "client library", "sdk"], "Language-specific client libraries and SDKs."),
            ("debugging", "Debugging", ["debugger", "profiler"], "Debuggers, tracers and profilers."),
            ("testing", "Testing", ["test runner", "qa", "browser testing"], "Test runners, fixtures and browser automation."),
            ("developer-productivity", "Developer Productivity", ["dev productivity", "workflow"], "Tools that remove friction from everyday development."),
            ("code-generators", "Code Generators", ["scaffolding", "boilerplate", "codegen"], "Scaffolding, boilerplate and code generation."),
            ("git-utilities", "Git Utilities", ["git", "version control"], "Git clients, hooks and history tools."),
            ("documentation", "Documentation Tools", ["docs site", "technical writing"], "Documentation generators, hosts and linters."),
            ("package-management", "Package Management", ["package manager", "dependency management"], "Package managers, registries and dependency updaters."),
        ],
    },
    {
        "id": "infrastructure",
        "name": "Infrastructure",
        "blurb": "Self-hosting, containers, databases, observability and deployment.",
        "children": [
            ("self-hosted", "Self-Hosted Software", ["selfhosted", "self-host", "homelab"], "Software you run on your own server."),
            ("containers", "Docker and Podman", ["docker", "podman", "container", "compose"], "Container runtimes, images and management UIs."),
            ("databases", "Databases", ["sql", "postgres", "sqlite", "nosql"], "Relational, document and key-value databases."),
            ("vector-databases", "Vector Databases", ["vector store", "embedding database"], "Stores built for embedding similarity search."),
            ("cloud-platforms", "Cloud Platforms", ["cloud", "iaas", "paas"], "Hosting platforms and cloud control planes."),
            ("monitoring", "Monitoring", ["uptime", "observability", "metrics"], "Uptime checks, metrics and alerting."),
            ("logging", "Logging", ["log aggregation", "log viewer"], "Log collection, search and retention."),
            ("hosting", "Hosting and Deployment", ["paas", "deploy", "static hosting"], "Where and how applications get deployed."),
            ("devops", "DevOps", ["infrastructure as code", "iac", "platform engineering"], "Infrastructure automation and platform tooling."),
            ("ci-cd", "CI/CD", ["continuous integration", "pipeline", "build"], "Build pipelines and release automation."),
            ("networking", "Networking", ["vpn", "proxy", "tunnel", "dns"], "Tunnels, proxies, VPNs and DNS."),
        ],
    },
    {
        "id": "everyday-tools",
        "name": "Everyday Digital Tools",
        "blurb": "Practical utilities for documents, media and files — mostly free, many browser-based.",
        "children": [
            ("pdf-tools", "PDF Tools", ["pdf editor", "merge pdf", "pdf"], "Editing, merging, signing and reading PDFs."),
            ("file-converters", "File Converters", ["convert", "converter", "format"], "Converting between file formats."),
            ("image-utilities", "Image Utilities", ["image editor", "photo", "screenshot"], "Editing, resizing and optimising images."),
            ("video-utilities", "Video Utilities", ["video editor", "trim video", "encode"], "Trimming, converting and encoding video."),
            ("audio-utilities", "Audio Utilities", ["audio editor", "record", "convert audio"], "Recording, trimming and converting audio."),
            ("metadata-tools", "Metadata Tools", ["exif", "exif remover", "document metadata"], "Viewing and removing EXIF and document metadata."),
            ("ocr", "OCR", ["text recognition", "scan to text"], "Turning images and scans into text."),
            ("compression", "Compression", ["zip", "archive", "minify"], "Archive tools and file size reduction."),
            ("qr-codes", "QR Code Tools", ["qr generator", "qr reader"], "Generating and scanning QR codes."),
            ("calculators", "Calculators", ["unit converter", "calculator"], "Online calculators and unit converters."),
            ("browser-utilities", "Browser Utilities", ["web tool", "online tool"], "Bookmarklets, extensions and in-browser helpers."),
            ("file-management", "File Management", ["file manager", "rename", "dedupe"], "Finding, renaming, organising and deduplicating files."),
            ("file-sharing", "File Sharing", ["file transfer", "send large files", "temporary upload"], "Sending files directly or through short-lived links."),
        ],
    },
    {
        "id": "business-startup",
        "name": "Business and Startup Tools",
        "blurb": "Tools for building, selling, marketing and running a small company.",
        "children": [
            ("saas", "SaaS Products", ["software as a service", "subscription software"], "Hosted subscription software."),
            ("startup-resources", "Startup Resources", ["founder resources", "indie hacker"], "Templates, launch lists and founder resources."),
            ("crm", "CRM", ["customer relationship management", "contacts", "pipeline"], "Contact and pipeline management."),
            ("marketing", "Marketing", ["campaigns", "email marketing"], "Campaign tools, email marketing and landing pages."),
            ("analytics", "Analytics", ["web analytics", "product analytics"], "Traffic and product analytics."),
            ("seo", "SEO", ["search engine optimization", "keyword research"], "Technical SEO, keywords and rank tracking."),
            ("geo", "GEO", ["generative engine optimization"], "Getting cited by generative answer engines."),
            ("aeo", "AEO", ["answer engine optimization"], "Structuring content to be extracted as an answer."),
            ("customer-support", "Customer Support", ["helpdesk", "live chat"], "Helpdesks, shared inboxes and chat widgets."),
            ("productivity", "Productivity", ["notes", "to do", "tasks", "knowledge base"], "Notes, tasks and personal organisation."),
            ("project-management", "Project Management", ["kanban", "issue tracker", "roadmap"], "Issue trackers, boards and planning."),
            ("automation", "Automation", ["no-code automation", "zapier alternative", "workflows"], "Connecting apps and automating steps."),
            ("ecommerce", "E-commerce", ["store", "shop", "checkout"], "Storefronts, payments and product catalogues."),
        ],
    },
    {
        "id": "privacy-security",
        "name": "Privacy and Security",
        "blurb": "Encryption, authentication, auditing and tools that keep data on your device.",
        "children": [
            ("encryption", "Encryption", ["encrypt", "gpg", "zero knowledge"], "Encrypting files, disks, messages and backups."),
            ("privacy-utilities", "Privacy Utilities", ["privacy", "tracker blocker", "anonymity"], "Blocking trackers, spoofing and reducing exposure."),
            ("password-managers", "Password Managers", ["passwords", "vault", "secrets"], "Credential and secret storage."),
            ("authentication", "Authentication", ["sso", "identity", "oauth", "2fa"], "Identity providers, SSO and two-factor auth."),
            ("security-auditing", "Security Auditing", ["vulnerability scanner", "sbom", "sast"], "Vulnerability scanning, SBOMs and code analysis."),
            ("secure-file-sharing", "Secure File Sharing", ["encrypted file transfer", "end to end"], "File transfer with end-to-end encryption."),
            ("metadata-removal", "Metadata Removal", ["strip metadata", "exif removal"], "Removing identifying metadata before publishing a file."),
        ],
    },
    {
        "id": "agent-ecosystem",
        "name": "Agent Ecosystem",
        "blurb": "MCP servers, agent frameworks, memory, orchestration and the registries that index them.",
        "children": [
            ("mcp-servers", "MCP Servers", ["model context protocol", "mcp"], "Servers exposing tools and data to MCP clients."),
            ("agent-frameworks", "Agent Frameworks", ["agent sdk", "agent library"], "Libraries for building agents."),
            ("agent-skills", "Agent Skills", ["skills", "tool definitions"], "Reusable skill packs and tool definitions for agents."),
            ("agent-memory", "Agent Memory", ["long term memory", "memory store"], "Persistent memory layers for agents."),
            ("agent-communication", "Agent Communication", ["a2a", "agent protocol", "messaging"], "Protocols and transports between agents."),
            ("agent-orchestration", "Agent Orchestration", ["workflow orchestration", "multi-agent"], "Coordinating multiple agents and tools."),
            ("public-apis", "Public APIs", ["api directory", "free api"], "Publicly available APIs with free tiers."),
            ("browser-agents", "Browser Agents", ["computer use", "browser automation"], "Agents that drive a browser or desktop."),
            ("tool-registries", "Tool Registries", ["registry", "directory", "index"], "Registries and indexes of tools, servers and APIs."),
        ],
    },
    {
        "id": "other",
        "name": "Other Categories",
        "blurb": "Desktop and mobile apps, browser extensions, design, data and collaboration.",
        "children": [
            ("desktop-apps", "Desktop Applications", ["desktop app", "native app"], "Installed applications for desktop operating systems."),
            ("mobile-apps", "Mobile Applications", ["android", "ios", "mobile app"], "Android and iOS applications."),
            ("browser-extensions", "Browser Extensions", ["extension", "add-on"], "Extensions for Chrome, Firefox, Safari and Edge."),
            ("open-source-alternatives", "Open-Source Alternatives", ["alternative", "oss alternative", "replacement"], "Open-source replacements for commercial products."),
            ("education", "Educational Software", ["learning", "study", "courses"], "Learning platforms, flashcards and study tools."),
            ("design-tools", "Design Tools", ["ui design", "graphic design", "fonts"], "Graphic, UI, vector and font tooling."),
            ("data-processing", "Data Processing", ["etl", "csv", "data cleaning"], "Cleaning, transforming and moving data."),
            ("collaboration", "Collaboration", ["wiki", "whiteboard", "shared docs"], "Shared documents, whiteboards and wikis."),
            ("real-time-communication", "Real-Time Communication", ["chat", "video call", "voip"], "Messaging, voice and video."),
        ],
    },
]

RELATED = {
    "pdf-tools": ["metadata-tools", "file-converters", "privacy-utilities"],
    "metadata-tools": ["metadata-removal", "privacy-utilities", "image-utilities"],
    "metadata-removal": ["metadata-tools", "privacy-utilities", "image-utilities"],
    "mcp-servers": ["ai-agents", "tool-registries", "public-apis"],
    "local-ai": ["ai-assistants", "llm-infrastructure", "privacy-utilities"],
    "self-hosted": ["containers", "hosting", "privacy-utilities"],
    "open-source-alternatives": ["saas", "self-hosted", "developer-tools"],
    "api-testing": ["api-development", "developer-productivity"],
    "cli-tools": ["developer-productivity", "automation"],
    "password-managers": ["encryption", "authentication", "privacy-utilities"],
}


CAPABILITIES = [
    ("text-generation", "Text generation", ["writing", "copywriting", "llm text"]),
    ("code-generation", "Code generation", ["codegen", "ai code"]),
    ("code-completion", "Code completion", ["autocomplete", "copilot"]),
    ("chat", "Chat", ["assistant", "conversation"]),
    ("search", "Search", ["query", "lookup"]),
    ("summarization", "Summarization", ["summarise", "tldr"]),
    ("translation", "Translation", ["translate"]),
    ("image-generation", "Image generation", ["text to image", "diffusion"]),
    ("image-editing", "Image editing", ["photo editing", "resize"]),
    ("video-editing", "Video editing", ["trim video", "encode"]),
    ("audio-editing", "Audio editing", ["trim audio", "normalize"]),
    ("speech-to-text", "Speech to text", ["transcription", "stt"]),
    ("text-to-speech", "Text to speech", ["tts", "voice synthesis"]),
    ("ocr", "OCR", ["text recognition", "scan"]),
    ("document-editing", "Document editing", ["pdf editing", "word processing"]),
    ("file-conversion", "File conversion", ["convert", "format conversion"]),
    ("compression", "Compression", ["zip", "archive", "minify"]),
    ("metadata-removal", "Metadata removal", ["strip exif", "anonymise file"]),
    ("encryption", "Encryption", ["encrypt", "zero knowledge"]),
    ("password-storage", "Password storage", ["vault", "credentials"]),
    ("authentication", "Authentication", ["sso", "2fa", "identity"]),
    ("api-testing", "API testing", ["http requests", "rest client"]),
    ("api-mocking", "API mocking", ["mock server", "stub"]),
    ("browser-automation", "Browser automation", ["playwright", "headless browser"]),
    ("web-scraping", "Web scraping", ["crawler", "extract html"]),
    ("database-query", "Database query", ["sql client", "db ui"]),
    ("vector-search", "Vector search", ["embedding search", "similarity search"]),
    ("monitoring", "Monitoring", ["uptime", "metrics"]),
    ("alerting", "Alerting", ["notifications", "on-call"]),
    ("logging", "Logging", ["log search", "log aggregation"]),
    ("ci-cd", "CI/CD", ["pipeline", "build automation"]),
    ("deployment", "Deployment", ["deploy", "hosting"]),
    ("container-management", "Container management", ["docker", "podman", "compose"]),
    ("self-hosting", "Self-hosting", ["self-hosted", "homelab"]),
    ("static-site-generation", "Static site generation", ["ssg", "docs site"]),
    ("note-taking", "Note taking", ["notes", "markdown notes"]),
    ("task-management", "Task management", ["todo", "kanban"]),
    ("file-sharing", "File sharing", ["send files", "transfer"]),
    ("qr-generation", "QR code generation", ["qr"]),
    ("diffing", "Diffing", ["compare", "merge conflict"]),
    ("testing", "Testing", ["run tests", "test runner", "qa automation"]),
    ("debugging", "Debugging", ["debugger", "breakpoints"]),
    ("linting", "Linting", ["static analysis", "format check"]),
    ("dependency-scanning", "Dependency scanning", ["sbom", "vulnerability scan"]),
    ("workflow-automation", "Workflow automation", ["zapier", "automate"]),
    ("offline-use", "Offline use", ["no internet", "local only"]),
    ("cli-access", "CLI access", ["command line", "terminal"]),
    ("mcp-server", "MCP server", ["model context protocol"]),
    ("webhook-delivery", "Webhooks", ["callback", "http hook"]),
    ("local-processing", "Local processing", ["on-device", "client side"]),
]

USE_CASES = [
    ("api-development", "API development", ["build api", "rest api"]),
    ("api-testing", "API testing", ["test endpoints", "postman"]),
    ("code-review", "Code review", ["pull request review", "pr review"]),
    ("debugging", "Debugging", ["fix bug", "troubleshoot"]),
    ("documentation", "Documentation", ["docs", "readme"]),
    ("testing", "Testing", ["qa", "test automation"]),
    ("content-writing", "Content writing", ["blogging", "copywriting"]),
    ("research", "Research", ["literature", "web research"]),
    ("learning", "Learning", ["study", "tutorial"]),
    ("design", "Design", ["ui design", "graphics"]),
    ("marketing", "Marketing", ["campaigns", "growth"]),
    ("seo", "SEO", ["search ranking", "keywords"]),
    ("analytics", "Analytics", ["traffic", "metrics"]),
    ("customer-support", "Customer support", ["helpdesk", "tickets"]),
    ("project-management", "Project management", ["tasks", "planning"]),
    ("note-taking", "Note taking", ["knowledge base", "second brain"]),
    ("pdf-editing", "PDF editing", ["merge pdf", "sign pdf"]),
    ("file-conversion", "File conversion", ["convert files", "export"]),
    ("image-editing", "Image editing", ["crop", "upscale"]),
    ("video-editing", "Video editing", ["trim", "subtitles"]),
    ("audio-editing", "Audio editing", ["podcast", "record"]),
    ("privacy-protection", "Privacy protection", ["block trackers", "anonymity"]),
    ("security-audit", "Security audit", ["vulnerability scan", "pentest"]),
    ("self-hosting", "Self-hosting", ["homelab", "own server"]),
    ("deployment", "Deployment", ["ship", "release"]),
    ("monitoring", "Monitoring", ["uptime", "alerts"]),
    ("data-analysis", "Data analysis", ["spreadsheet", "bi"]),
    ("data-cleaning", "Data cleaning", ["etl", "csv cleanup"]),
    ("automation", "Automation", ["workflow", "no-code"]),
    ("agent-orchestration", "Agent orchestration", ["multi-agent", "agent workflow"]),
    ("memory-management", "Agent memory", ["context store", "recall"]),
    ("browser-automation", "Browser automation", ["scrape", "headless"]),
    ("web-scraping", "Web scraping", ["crawl", "extract"]),
    ("prototyping", "Prototyping", ["mockup", "mvp"]),
    ("collaboration", "Collaboration", ["shared workspace", "team"]),
    ("communication", "Communication", ["chat", "video call"]),
    ("password-management", "Password management", ["credentials", "vault"]),
    ("file-sharing", "File sharing", ["send large files", "we transfer"]),
    ("backup", "Backup", ["snapshot", "restore"]),
    ("email", "Email", ["inbox", "smtp"]),
    ("ecommerce", "E-commerce", ["store", "checkout"]),
]


def write_vocab() -> None:
    doc = {
        "version": 1,
        "updated": "2026-12-28",
        "notes": "Controlled vocabulary. Ids are stable; aliases exist for search only.",
        "supported_platforms": ["web", "windows", "macos", "linux", "android", "ios", "docker", "self-hosted", "cli", "api", "browser-extension"],
        "pricing_models": ["free", "freemium", "open_source", "paid", "free_trial", "contact_sales", "unknown"],
        "verification_statuses": ["verified", "maintainer_submitted", "unverified", "stale"],
        "data_collection": ["none", "minimal", "telemetry", "personal_data", "unknown"],
        "tool_statuses": ["active", "deprecated", "unmaintained", "removed"],
        "capabilities": [{"id": a, "name": b, "aliases": c} for a, b, c in CAPABILITIES],
        "use_cases": [{"id": a, "name": b, "aliases": c} for a, b, c in USE_CASES],
    }
    out = ROOT / "data" / "taxonomy.json"
    out.write_text(json.dumps(doc, indent=2) + "\n")
    print(f"wrote {out}: {len(CAPABILITIES)} capabilities, {len(USE_CASES)} use cases")


def main() -> int:
    write_vocab()
    cats = []
    for g in GROUPS:
        cats.append(
            {
                "id": g["id"],
                "name": g["name"],
                "parent": None,
                "aliases": [],
                "related": [],
                "description": g["blurb"],
            }
        )
        child_ids = [c[0] for c in g["children"]]
        for cid, name, aliases, blurb in g["children"]:
            cats.append(
                {
                    "id": cid,
                    "name": name,
                    "parent": g["id"],
                    "aliases": aliases,
                    "related": RELATED.get(cid, [c for c in child_ids if c != cid][:2]),
                    "description": blurb,
                }
            )
    doc = {
        "version": 1,
        "updated": "2026-12-28",
        "notes": "Stable ids are the contract. Never rename an id; add an alias and deprecate instead.",
        "categories": cats,
    }
    OUT.write_text(json.dumps(doc, indent=2) + "\n")
    print(f"wrote {OUT} with {len(cats)} categories")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
