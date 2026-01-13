# Developer Handoff: GenMeida Pipeline

This document serves as a comprehensive guide for developers and AI agents maintaining or extending the GenMeida Ad Production Pipeline.

## 1. System Overview

The **GenMeida Pipeline** is a multi-agent system built on the **Google Agent Development Kit (ADK)**. It orchestrates the creation of marketing assets (Images, Videos) using Vertex AI models (Imagen 4 Ultra, Veo 3) and enforces brand quality through a specialized Review Agent.

### Core Architecture
-   **Orchestrator**: `creative_agent` (Creative Strategist)
-   **Specialists**: `image_agent` (Imagen 4), `video_agent` (Veo 3)
-   **Quality Assurance**: `review_agent` (Brand Review)
-   **Infrastructure**:
    -   **Runner**: `InMemoryRunner` (running locally via `main.py`).
    -   **Artifacts**: `GcsArtifactService` (persisting to Google Cloud Storage).
    -   **Model Access**: `google-genai` SDK.

## 2. Codebase Map

| File Path | Description | Key Responsibilities |
| :--- | :--- | :--- |
| `backend/main.py` | Entry Point | Initializes agents, `InMemoryRunner`, and `GcsArtifactService`. **Critical**: Explicitly creates sessions and overrides artifact service on runner. |
| `backend/creative_agent/agent.py` | Orchestrator Agent | Managing the creative lifecycle. Defines the `LlmAgent` and tools for sub-agents. |
| `backend/image_agent/agent.py` | Image Specialist | Prompts Imagen 4 Ultra. Contains `generate_image` tool wrappers. |
| `backend/image_editor_agent/agent.py` | Image Editor | Multi-turn editing using Gemini 3 Pro (Global). Contains `edit_image` tool. |
| `backend/video_agent/agent.py` | Video Specialist | Prompts Veo 3. Contains `generate_video` tool wrappers. |
| `backend/review_agent/agent.py` | Quality Gate | Reviews assets. **Critical**: Uses `load_artifacts` tool to visually inspect GCS contents. |
| `backend/tools/media_tools.py` | Tool Implementation | interacting with `google-genai` SDK. Handles GCS I/O via `ArtifactService`. |
| `backend/services.py` | Shared State | Global access to `ArtifactService` instance (singleton pattern). |
| `backend/test_pipeline.py` | Verification | Mock-based prompt flow verification (does not call real APIs). |

## 3. Critical Implementation Details

### ADK & Imports
-   **Strict Import Paths**: Always use `from google.adk.agents import LlmAgent`, `from google.adk.tools import BaseTool`, `from google.adk.runners import InMemoryRunner`. Do not use `google.genai.adk` (deprecated/incorrect path).
-   **Agent Configuration**: `LlmAgent` expects the system prompt in the `instruction` argument (not `system_instruction` which causes Pydantic errors).

### Artifact Service & GCS
-   **Service Injection**: logic in `main.py` explicitly instantiates `GcsArtifactService` (requires `ARTIFACT_BUCKET_NAME` env var) and attaches it to `runner.artifact_service`.
-   **Session Scope**: To save artifacts associated with a specific user session, **tools must request `ToolContext`**.
    -   Example in `media_tools.py`: `async def tool_fn(..., tool_context: ToolContext):`
    -   Access session ID via `tool_context.session.id`.
    -   Pass this ID to `service.save_artifact(..., session_id=session_id)`.
-   **GCS URIs**: `ArtifactService` constructs URIs ending in version numbers (e.g., `.../filename.png/0`).
    -   **Veo Compatibility**: Veo can read these URIs directly (`gs://...`). No special copying logic is currently required (reverted in previous iteration).

### Runner Mechanics
-   **Session Creation**: `InMemoryRunner` does *not* auto-create sessions. You must call `await runner.session_service.create_session(...)` before running loop.
-   **Async Loop**: Use `runner.run_async(...)` which returns an async generator yielding events. Access `event.content.parts` for response text.

## 4. Operational Guide

### Environment Setup
Ensure `.env` in `backend/` contains:
```bash
GOOGLE_CLOUD_PROJECT=...
GOOGLE_CLOUD_LOCATION=...
GOOGLE_GENAI_USE_VERTEXAI=True
ARTIFACT_BUCKET_NAME=... # Must be an existing bucket user has write access to
```

### Running the Pipeline
```bash
python3 -m backend.main
```
*Note: Run from project root to ensure module resolution.*

### Debugging
-   **Logging**: `media_tools.py` prints prompt previews and GCS URIs to stdout.
-   **ADK Debug**: If runner fails with "Session not found", check `create_session` call in `main.py`.
-   **Veo Errors**: If Veo fails with "No such object", verify the GCS URI exists using `gsutil` or the provided `debug_gcs_path.py` script concept.
