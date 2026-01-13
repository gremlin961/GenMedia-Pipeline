import asyncio
import sys
import os
from unittest.mock import MagicMock, AsyncMock

# Mock google.genai BEFORE importing backend modules
mock_genai = MagicMock()
sys.modules["google"] = MagicMock()
sys.modules["google.genai"] = mock_genai
sys.modules["google.genai.types"] = MagicMock()

# Mock Client
mock_client = MagicMock()
mock_genai.Client.return_value = mock_client

# Mock generating images/videos results
# Mock generating images/videos results
mock_client.models.generate_images.return_value.generated_images = [MagicMock(image=MagicMock(image_bytes=b"fake_image_bytes"))]

# Mock generate_content for Gemini 3 (Image)
mock_part = MagicMock()
mock_part.inline_data.data = b"fake_gemini_image_bytes"
mock_part.inline_data.mime_type = "image/png"
mock_candidate = MagicMock()
mock_candidate.content.parts = [mock_part]
mock_client.models.generate_content.return_value.candidates = [mock_candidate]

mock_client.models.generate_videos.return_value = MagicMock()
# Mock video uri
mock_client.models.generate_videos.return_value.result.generated_videos = [MagicMock(video=MagicMock(uri="gs://mock-bucket/video.mp4"))]

# Mock backend.services
mock_services = MagicMock()
sys.modules["backend.services"] = mock_services
mock_artifact_service = AsyncMock()
mock_services.get_artifact_service.return_value = mock_artifact_service
mock_artifact_service.save_artifact.return_value = 1
mock_artifact_service.get_artifact_version.return_value = MagicMock(canonical_uri="gs://mock-bucket/artifact.png")
mock_artifact_service.bucket_name = "mock-bucket"

sys.modules["dotenv"] = MagicMock()

# Mock google.adk if not installed
try:
    import google.adk
except ImportError:
    print("ADK not found, mocking `google.adk` for testing logic...")
    mock_adk = MagicMock()
    sys.modules["google.adk"] = mock_adk
    sys.modules["google.adk.agents"] = MagicMock()
    sys.modules["google.adk.tools"] = MagicMock()
    sys.modules["google.adk.runners"] = MagicMock()
    sys.modules["google.adk.artifacts"] = MagicMock()
    
    # Mock specific classes
    class MockLlmAgent:
        def __init__(self, model, name, instruction=None, tools=None, system_instruction=None):
            self.model = model
            self.name = name
            self.instruction = instruction or system_instruction
            self.tools = tools or []
        
        def __call__(self, *args, **kwargs):
            return "Mock response"

    # Mock AgentTool
    class MockAgentTool:
        def __init__(self, agent):
            self.agent = agent

    # Mock Runner
    class MockInMemoryRunner:
        def __init__(self, agent, app_name=None):
            self.agent = agent
            self.app_name = app_name or "InMemoryRunner"
            self.artifact_service = None # Will be set by main.py
            self.session_service = MagicMock()
            self.session_service.create_session = AsyncMock()
        
        async def run_async(self, session_id, user_id, new_message, **kwargs):
            # Simulate generic response based on stage
            content_text = ""
            # Extract text from type.Content mock if possible, or just assume it works
            # In test we might pass a real or mock object.
            # For simplicity, we yield a mock event with content.
            
            # Simple yield
            event = MagicMock()
            event.content.parts = [MagicMock(text="Mock response")]
            yield event

    mock_adk.LlmAgent = MockLlmAgent
    mock_adk.AgentTool = MockAgentTool
    mock_adk.InMemoryRunner = MockInMemoryRunner
    
    # Also attach to submodules
    sys.modules["google.adk.agents"].LlmAgent = MockLlmAgent
    sys.modules["google.adk.tools"].AgentTool = MockAgentTool
    sys.modules["google.adk.runners"].InMemoryRunner = MockInMemoryRunner

# Mock input function
original_input = __builtins__.input
input_mock_responses = [
    "I want a holiday ad for a coffee brand called 'WarmMug'.", # Campaign idea
    "Hex #8B4513, warm and inviting voice.", # Brand ID
    "Holiday shoppers looking for cozy moments.", # Audience
    "15-second emotional story.", # Goal
    "Laika Studios Claymation style.", # Aesthetic
    "exit" # Exit loop
]
# Create an iterator that doesn't run out easily
input_iterator = iter(input_mock_responses + ["exit"] * 10)

def mock_input(prompt=None):
    try:
        val = next(input_iterator)
        print(f"You: {val}")
        return val
    except StopIteration:
        return "exit"

# Patch input
__builtins__.input = mock_input

async def run_test():
    print("Starting Test Pipeline...")
    try:
        # We need to make sure backend is in path
        sys.path.append(os.getcwd())
        
        # Now import main
        from backend.main import main
        
        # Run main
        await main()
        print("\nTest Prompt Flow Completed Successfully.")
    except Exception as e:
        print(f"\nTest Failed with error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(run_test())
