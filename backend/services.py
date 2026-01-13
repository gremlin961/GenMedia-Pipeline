from typing import Optional
# Try to import GcsArtifactService, fallback to InMemory if strictly needed for specific envs, 
# but user asked for ADK artifact service.
# Assuming correct import based on google-adk package structure.
# We will initialize this in main.py or here if we can load env vars.

artifact_service = None

def get_artifact_service():
    global artifact_service
    return artifact_service

def set_artifact_service(service):
    global artifact_service
    artifact_service = service
