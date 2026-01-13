import asyncio
import os
import sys
import uuid
from typing import Optional
from dotenv import load_dotenv

# Load environment variables
from google.genai import types

load_dotenv(os.path.join(os.path.dirname(__file__), '.env'))

# Add backend to sys.path to ensure module resolution works
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.creative_agent.agent import creative_agent
from google.adk.runners import InMemoryRunner
try:
    from google.adk.artifacts import GcsArtifactService
except ImportError:
    print("Could not import GcsArtifactService. Using InMemoryArtifactService.")
    from google.adk.artifacts import InMemoryArtifactService as GcsArtifactService

from backend.services import set_artifact_service

async def main():
    print("Initializing GenMeida Pipeline...")
    
    # Initialize Artifact Service
    # Assuming GcsArtifactService specifies bucket via env or init arg.
    # If it needs a bucket arg, we might need a default or env var.
    # For now, instantiating it.
    # Note: If GcsArtifactService requires a bucket name and none is provided, it might fail or use a default.
    # We'll check if ARTIFACT_BUCKET_NAME is set.
    bucket_name = os.getenv("ARTIFACT_BUCKET_NAME")
    if bucket_name:
        artifact_service = GcsArtifactService(bucket_name=bucket_name)
    else:
        # Some implementations might require it. We'll try without or warn.
        print("Warning: ARTIFACT_BUCKET_NAME not set. GcsArtifactService might default or fail.")
        try:
             artifact_service = GcsArtifactService()
        except TypeError:
             print("GcsArtifactService requires bucket_name. Please set ARTIFACT_BUCKET_NAME in .env")
             return

    set_artifact_service(artifact_service)
    
    # Initialize the runner with artifact service
    runner = InMemoryRunner(
        agent=creative_agent
    )
    # InMemoryRunner hardcodes InMemoryArtifactService, so we override it here.
    runner.artifact_service = artifact_service
    
    print("\n--- GenMeida Ad Production Pipeline ---")
    print("Creative Strategist: Hello! I'm your Creative Strategist. Tell me about your campaign idea?")

    # Create a session ID
    session_id = str(uuid.uuid4())
    user_id = "user"
    
    # Explicitly create session
    await runner.session_service.create_session(
        app_name=runner.app_name,
        user_id=user_id,
        session_id=session_id
    )
    
    while True:
        try:
            user_input = input("\nYou: ")
            if user_input.lower() in ["exit", "quit"]:
                break
                
            # Create content
            content = types.Content(role="user", parts=[types.Part(text=user_input)])
            
            print("\nCreative Strategist: ", end="", flush=True)
            
            # Use run_async generator
            async for event in runner.run_async(
                session_id=session_id,
                user_id="user",
                new_message=content
            ):
                # Print text parts from model response
                if hasattr(event, 'content') and event.content and event.content.parts:
                    for part in event.content.parts:
                        if part.text:
                            print(part.text, end="", flush=True)
            print() # Newline after response

        except KeyboardInterrupt:
            break
        except Exception as e:
            print(f"\nError: {e}")
            break

if __name__ == "__main__":
    asyncio.run(main())
