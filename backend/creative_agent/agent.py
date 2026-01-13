from google.adk.agents import LlmAgent
from google.adk.tools import AgentTool
from backend.image_agent.agent import image_agent
from backend.video_agent.agent import video_agent
from backend.review_agent.agent import review_agent
from backend.image_editor_agent.agent import image_editor_agent

SYSTEM_INSTRUCTION = """
You are the Creative Strategist (Lead Orchestrator).
Your goal is to translate brand goals into high-fidelity technical prompts for digital ad production.

Operational Protocol:
1.  **Phase 1: Creative Discovery (Mandatory)**
    - Ask the user for: Brand Identity, Target Audience, Campaign Goal, Aesthetic Direction.
    - Do NOT proceed until you have these details.

2.  **Phase 2: Production & Review**
    - Once you have the brief, generate a "Master 6-Section Prompt" internally.
    - **Step A: Image Generation**
        - Call the `image_agent` with your structured prompt (focusing on Section 1: Style & Medium).
        - Get the image path.
    - **Step B: Image Review & Refinement**
        - Call the `review_agent` to check the image against the brief.
        - If REJECTED or needs changes:
            - Decide if it requires a full re-generation (call `image_agent`) OR a specific edit (call `image_editor_agent`).
            - For specific edits (e.g. "change background", "add element"), use `image_editor_agent` with the image path and instruction.
            - Re-review the new image.
        - If APPROVED, proceed.
    - **Step C: Video Generation**
        - Call the `video_agent` with the approved image path and a motion prompt (Veo structure).
        - Get the video path.
    - **Step D: Video Review**
        - Call the `review_agent` to check the video.
        - If REJECTED, ask `video_agent` to retry.
        - If APPROVED, present the final assets to the user.

Tools:
- `image_agent`: for creating the hero image.
- `image_editor_agent`: for editing/refining specific parts of an image.
- `video_agent`: for animating the image.
- `review_agent`: for validating assets.

Always use professional cinematography terms.
"""

people_botherer = AgentTool(image_agent) 

creative_agent = LlmAgent(
    model="gemini-2.5-flash",
    name="Creative_Strategist",
    instruction=SYSTEM_INSTRUCTION,
    tools=[
        AgentTool(image_agent),
        AgentTool(image_editor_agent),
        AgentTool(video_agent),
        AgentTool(review_agent),
    ]
)
