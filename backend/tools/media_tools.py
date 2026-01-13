import os
import time
import asyncio
import uuid
from typing import Optional
from google import genai
from google.genai import types
from google.genai.types import GenerateImagesConfig, GenerateVideosConfig, Image, Modality, GenerateContentConfig

# Import ToolContext
from google.adk.tools import ToolContext

# Initialize client
client = genai.Client()

from backend.services import get_artifact_service

APP_NAME = os.getenv("APP_NAME", "genmeida-pipeline")
USER_ID = "genmeida_system"

async def _save_to_artifact_service(data: bytes, mime_type: str, filename: str, session_id: Optional[str] = None) -> str:
    service = get_artifact_service()
    if not service:
        print("ArtifactService not available. Returning None.")
        return "ERROR_NO_ARTIFACT_SERVICE"
    
    try:
        # Create Part from bytes
        part = types.Part.from_bytes(data=data, mime_type=mime_type)
        
        # Save artifact using session_id if provided
        version_id = await service.save_artifact(
            app_name=APP_NAME,
            user_id=USER_ID,
            filename=filename,
            artifact=part,
            session_id=session_id
        )
        
        # Get canonical URI
        meta = await service.get_artifact_version(
            app_name=APP_NAME,
            user_id=USER_ID,
            filename=filename,
            session_id=session_id,
            version=version_id
        )
        
        uri = meta.canonical_uri if meta and meta.canonical_uri else f"artifact://{APP_NAME}/{USER_ID}/{filename}/{version_id}"
        return uri
        
    except Exception as e:
        print(f"Error saving artifact: {e}")
        return f"ERROR_SAVING_ARTIFACT: {str(e)}"

async def generate_image_imagen_4(prompt: str, tool_context: ToolContext) -> str:
    """
    Generates an image using Imagen 4 Ultra.
    
    Args:
        prompt: The full technical prompt for the image.
        tool_context: The adk tool context.
        
    Returns:
        The URI of the generated image (GCS uri via ArtifactService).
    """
    print(f"\n[Imagen 4 Ultra] Generating image for prompt:\n{prompt[:100]}...")
    
    try:
        # Run sync API in thread to avoid blocking loop
        response = await asyncio.to_thread(
            client.models.generate_images,
            model="imagen-4.0-generate-001",
            prompt=prompt,
            config=GenerateImagesConfig(
                image_size="2K",
            )
        )
        
        if response.generated_images:
            image_bytes = response.generated_images[0].image.image_bytes
            filename = f"imagen_{uuid.uuid4()}.png"
            
            # Extract session_id from context
            session_id = tool_context.session.id if tool_context and tool_context.session else None
            
            uri = await _save_to_artifact_service(image_bytes, "image/png", filename, session_id=session_id)
            print(f"Created output image: {uri}")
            return uri
        else:
            print("No images generated.")
            return "ERROR_NO_IMAGE"
            
    except Exception as e:
        print(f"Error producing image with Imagen 4: {e}")
        return f"ERROR: {str(e)}"

async def generate_image_gemini_3(prompt: str, tool_context: ToolContext) -> str:
    """
    Generates an image using Gemini 3 Pro Image (Preview).
    
    Args:
        prompt: The full technical prompt for the image.
        tool_context: The adk tool context.
        
    Returns:
        The URI of the generated image.
    """
    print(f"\n[Gemini 3 Pro Image] Generating image for prompt:\n{prompt[:100]}...")
    
    try:
        response = await asyncio.to_thread(
            client.models.generate_content,
            model="gemini-3-pro-image-preview",
            contents=prompt,
            config=GenerateContentConfig(
                response_modalities=[Modality.IMAGE],
            )
        )
        
        # Extract image from candidates
        if response.candidates and response.candidates[0].content.parts:
            for part in response.candidates[0].content.parts:
                if part.inline_data:
                    image_bytes = part.inline_data.data
                    filename = f"gemini3_{uuid.uuid4()}.png"
                    # Determine mime type if possible, else default png
                    mime_type = part.inline_data.mime_type or "image/png"
                    
                    # Extract session_id from context
                    session_id = tool_context.session.id if tool_context and tool_context.session else None
                    
                    uri = await _save_to_artifact_service(image_bytes, mime_type, filename, session_id=session_id)
                    print(f"Created output image: {uri}")
                    return uri
        
        print("No images generated.")
        return "ERROR_NO_IMAGE"

    except Exception as e:
        print(f"Error producing image with Gemini 3: {e}")
        return f"ERROR: {str(e)}"

async def generate_video_veo_3(image_path: str, prompt: str, output_gcs_uri: str, tool_context: ToolContext) -> str:
    """
    Generates a video using Veo 3.1 from an image.
    
    Args:
        image_path: Path/URI to the source image.
        prompt: The motion/video generation prompt.
        output_gcs_uri: (Optional) GCS URI where video should be saved. If None, uses a default in artifact bucket.
        tool_context: The adk tool context.
        
    Returns:
        The GCS URI of the generated video.
    """
    print(f"\n[Veo 3.1] Generating video from {image_path} with prompt:\n{prompt[:100]}...")
    
    # Resolve output URI if not provided or valid
    if not output_gcs_uri or "gs://" not in output_gcs_uri:
        service = get_artifact_service()
        if service and hasattr(service, 'bucket_name'):
            # Construct a safe path in the artifact bucket
            output_gcs_uri = f"gs://{service.bucket_name}/{APP_NAME}/videos/{uuid.uuid4()}.mp4"
        else:
            return "ERROR: output_gcs_uri required unless ArtifactService is available with bucket_name."

    try:
        # Check image source
        image_input = None
        if image_path.startswith("gs://"):
            image_input = Image(gcs_uri=image_path, mime_type="image/png")
        elif os.path.exists(image_path):
            with open(image_path, "rb") as f:
                image_input = Image(image_bytes=f.read(), mime_type="image/png")
        else:
             return f"ERROR: Invalid image path: {image_path}"

        # API call
        operation = await asyncio.to_thread(
            client.models.generate_videos,
            model="veo-3.1-generate-001",
            prompt=prompt,
            image=image_input,
            config=GenerateVideosConfig(
                aspect_ratio="16:9",
                output_gcs_uri=output_gcs_uri,
            )
        )
        
        print("Waiting for video generation operation...")
        # Polling loop
        while not operation.done:
            await asyncio.sleep(15)
            try:
                 operation = await asyncio.to_thread(client.operations.get, operation)
            except Exception:
                 pass
        
        if operation.error:
             print(f"Video generation failed with error: {operation.error}")
             return f"ERROR_VEO_FAILED: {operation.error}"

        if operation.result:
             # Depending on SDK, result might be the response object directly
             # or we might need to access .generated_videos
             try:
                 # Try accessing result attributes safely
                 res = operation.result
                 if hasattr(res, 'generated_videos') and res.generated_videos:
                     video_uri = res.generated_videos[0].video.uri
                     print(f"Created output video: {video_uri}")
                     return video_uri
             except Exception as e:
                 print(f"Error accessing operation result: {e}")
        
        print(f"Operation done but ambiguous result. Metadata: {operation.metadata}")
        return "ERROR_NO_VIDEO_RESPONSE"

    except Exception as e:
        print(f"Error producing video with Veo 3: {e}")
        return f"ERROR: {str(e)}"

async def edit_image_gemini_3(prompt: str, image_uri: str, tool_context: ToolContext) -> str:
    """
    Edits an existing image using Gemini 3 Pro Image (Preview) in Global region.
    
    Args:
        prompt: The editing instruction (e.g., "Make the background blue").
        image_uri: The GCS URI of the source image to edit.
        tool_context: The adk tool context.
        
    Returns:
        The URI of the edited image (saved as a new version).
    """
    print(f"\n[Gemini 3 Pro Image (Global)] Editing image {image_uri} with prompt:\n{prompt[:100]}...")
    
    try:
        # Initialize a client in the "global" location for this specific request
        global_client = genai.Client(location="global")
        
        # Prepare content: Text instruction + Source Image
        response = await asyncio.to_thread(
            global_client.models.generate_content,
            model="gemini-3-pro-image-preview",
            contents=[
                types.Part.from_uri(file_uri=image_uri, mime_type="image/png"),
                prompt
            ],
            config=GenerateContentConfig(
                response_modalities=[Modality.IMAGE],
            )
        )
        
        # Extract image from candidates
        if response.candidates and response.candidates[0].content.parts:
            for part in response.candidates[0].content.parts:
                if part.inline_data:
                    image_bytes = part.inline_data.data
                    
                    # Parse filename from the input URI to create a new version of the SAME file
                    filename = f"edited_{uuid.uuid4()}.png" # Fallback
                    parts = image_uri.split('/')
                    for p in reversed(parts):
                        if p.lower().endswith('.png'):
                            filename = p
                            break
                    
                    # Extract session_id from context
                    session_id = tool_context.session.id if tool_context and tool_context.session else None
                    
                    uri = await _save_to_artifact_service(image_bytes, "image/png", filename, session_id=session_id)
                    print(f"Created edited image version: {uri}")
                    return uri
        
        print("No edited images generated.")
        return "ERROR_NO_EDITED_IMAGE"

    except Exception as e:
        print(f"Error editing image with Gemini 3: {e}")
        return f"ERROR: {str(e)}"
