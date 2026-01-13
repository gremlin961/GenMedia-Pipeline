# GenMeida Pipeline

A multi-agent AI system for automated digital ad production, built with Google's Agent Development Kit (ADK) and Vertex AI (Imagen 4 Ultra, Veo 3).

## Overview

The GenMeida Pipeline acts as an autonomous creative agency. You provide a campaign brief, and the system orchestrates specialized AI agents to:
1.  **Strategize**: Refine the creative concept and demographics.
2.  **Generate Images**: Create high-fidelity hero images using Imagen 4 Ultra.
3.  **Verify Quality**: Review assets against brand guidelines using a dedicated Review Agent.
4.  **Animate**: Produce 16:9 video ads from approved images using Veo 3.

## Architecture

-   **Creative Strategist**: The conductor agent that interfaces with the user.
-   **Image Agent**: Uses Imagen 4 Ultra for photorealistic asset creation.
-   **Video Agent**: Uses Veo 3 for image-to-video generation.
-   **Review Agent**: A "Quality Gate" that visually inspects generated artifacts to ensure prompt adherence and brand safety.

## Requirements

-   Python 3.10+
-   Google Cloud Project with Vertex AI enabled.
-   Google Cloud Storage Bucket (for artifact persistence).
-   `gcloud` CLI authenticated.

## Setup

1.  **Clone the repository** (if applicable).
2.  **Install Dependencies**:
    ```bash
    pip install -r backend/requirements.txt
    ```
3.  **Configuration**:
    Create a `.env` file in the `backend/` directory:
    ```bash
    GOOGLE_CLOUD_PROJECT=your-project-id
    GOOGLE_CLOUD_LOCATION=us-central1 # e.g., us-central1
    GOOGLE_GENAI_USE_VERTEXAI=True
    ARTIFACT_BUCKET_NAME=your-gcs-bucket-name
    ```

## Usage

Run the pipeline from the project root:

```bash
python3 -m backend.main
```

Follow the interactive prompts to define your ad campaign.

## Documentation

For deep technical details, architecture diagrams, and maintenance guides, see [DEVELOPER_HANDOFF.md](DEVELOPER_HANDOFF.md).
