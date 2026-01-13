import asyncio
import os
import sys
from dotenv import load_dotenv
from google.cloud import storage
from google.genai import types

# Load env
load_dotenv(os.path.join(os.path.dirname(__file__), 'backend/.env'))
sys.path.append(os.path.abspath('.'))

try:
    from google.adk.artifacts import GcsArtifactService
except ImportError as e:
    print(f"GcsArtifactService import failed: {e}")
    sys.exit(1)

BUCKET_NAME = os.getenv("ARTIFACT_BUCKET_NAME")
print(f"Bucket: {BUCKET_NAME}")

async def main():
    service = GcsArtifactService(bucket_name=BUCKET_NAME)
    filename = "test_debug.txt"
    data = b"Hello GCS"
    
    print("Saving artifact...")
    part = types.Part.from_bytes(data=data, mime_type="text/plain")
    version = await service.save_artifact(
        app_name="genmeida-pipeline",
        user_id="debug_user",
        filename=filename,
        artifact=part,
        session_id="debug_session"
    )
    print(f"Saved version: {version}")
    
    meta = await service.get_artifact_version(
        app_name="genmeida-pipeline",
        user_id="debug_user",
        filename=filename,
        session_id="debug_session",
        version=version
    )
    uri = meta.canonical_uri
    print(f"Canonical URI: {uri}")
    
    # Verify existence via Storage Client
    client = storage.Client()
    bucket = client.bucket(BUCKET_NAME)
    # Parse blob name from URI: gs://bucket/blob_name
    if uri.startswith(f"gs://{BUCKET_NAME}/"):
        blob_name = uri.replace(f"gs://{BUCKET_NAME}/", "")
        print(f"Checking blob: {blob_name}")
        blob = bucket.blob(blob_name)
        if blob.exists():
            print("Blob EXISTS at canonical URI.")
        else:
            print("Blob does NOT exist at canonical URI.")
            
            # Check without version suffix if it ends with /0
            if blob_name.endswith("/0"):
                alt_name = blob_name[:-2]
                print(f"Checking alt blob: {alt_name}")
                alt_blob = bucket.blob(alt_name)
                if alt_blob.exists():
                     print(f"Blob EXISTS at alt path: {alt_name}")
    else:
        print("URI does not match bucket pattern.")

if __name__ == "__main__":
    asyncio.run(main())
