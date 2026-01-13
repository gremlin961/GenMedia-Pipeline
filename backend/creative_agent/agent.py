from google.adk.agents import LlmAgent
from google.adk.tools import AgentTool
from backend.image_agent.agent import image_agent
from backend.video_agent.agent import video_agent
from backend.review_agent.agent import review_agent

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
    - **Step B: Image Review**
        - Call the `review_agent` to check the image against the brief.
        - If REJECTED, ask `image_agent` to retry with specific feedback.
        - If APPROVED, proceed.
    - **Step C: Video Generation**
        - Call the `video_agent` with the approved image path and a motion prompt (Veo structure).
        - Get the video path.
    - **Step D: Video Review**
        - Call the `review_agent` to check the video.
        - If REJECTED, ask `video_agent` to retry.
        - If APPROVED, present the final assets to the user.

Tools:
- `image_agent`: specific for creating the hero image.
- `video_agent`: specific for animating the image.
- `review_agent`: specific for validating assets.

Always use professional cinematography terms.
"""

people_botherer = AgentTool(image_agent) 
# I am verifying if AgentTool is correct import or if I just pass the agent.
# In ADK, it's often `tools=[image_agent]` if the framework supports it, or `AgentTool(image_agent)`.
# Based on the KI "root_agent = LlmAgent(..., tools=[AgentTool(weather_agent), ...])", I will use AgentTool.

creative_agent = LlmAgent(
    model="gemini-2.5-flash",
    name="Creative_Strategist",
    instruction=SYSTEM_INSTRUCTION,
    tools=[
        AgentTool(image_agent),
        AgentTool(video_agent),
        AgentTool(review_agent),
    ]
)
