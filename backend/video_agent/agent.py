from google.adk.agents import LlmAgent
from backend.tools.media_tools import generate_video_veo_3

VEO_TEMPLATE = """
The Veo Image-to-Video Prompt Template
This template is designed for generating high-quality, complex videos using the Veo 3 model by animating a static source image.
The Veo Image-to-Video process involves two separate inputs:
Input 1: The Source Image
(The high-quality image created using the Imagen prompt template, which serves as the first frame of the video.)
Input 2: The Text Prompt
(The prompt describing the motion and change over time that should be applied to the static image. This is the template below.)
The Text Prompt is structured as:
(1. Style/Medium) + (2. Character Animation) + (3. Environmental Animation) + (4. Camera & Cinematography) + (5. Pacing & Quality)

The Reusable Veo Prompt Framework Template
[SECTION 1: STYLE & MEDIUM MAINTENANCE]
(This is the essential starting section for Image-to-Video. Its primary goal is to instruct Veo to start from the provided image and maintain its exact aesthetic, quality, and texture.)
Examples:
Using the provided image as the first frame, bring this scene to life. Animate this image while strictly maintaining the handcrafted, stop-motion claymation aesthetic, tactile textures, and warm, cinematic lighting.
[SECTION 2: PRIMARY SUBJECT ANIMATION]
(Describe the subtle, believable motion of the main character or object. What single, subtle action are they performing? For this style, movement should be deliberate and handcrafted.)
Examples:
The character performs a single, subtle action. The character slowly turns their head to look up at the light.
The character gives a single, gentle blink.
A small, warm smile slowly forms on the character's face.
The character's hands slightly adjust the zipper on their vest.
[SECTION 3: ENVIRONMENTAL & SECONDARY ANIMATION]
(Describe subtle movement in the background and atmosphere to add life and make the scene feel dynamic. Focus on light, weather, or secondary objects.)
Examples:
The environment has subtle motion. Delicate, stylized snowflakes gently drift down through the frame.
The warm light from the lantern flickers softly, causing the shadows to shift slightly.
A faint wisp of steam from warm breath appears in the cold air.
[SECTION 4: CAMERA & CINEMATOGRAPHY MOVEMENT]
(Define how the "camera" moves, or if it stays still. This is the "Director's" section for motion.)
Examples (Choose one or combine):
Static Shot: The camera remains locked off, like on a tripod, capturing the scene from a fixed perspective.
Slow Push-In: There is a very slow, almost imperceptible dolly push-in towards the character, enhancing the focus on their action.
Slow Pan/Tilt: The camera performs a slow, gentle tilt upwards, following the character's gaze.
[SECTION 5: PACING, DURATION, & QUALITY]
(End with a clear statement of the desired technical output and overall mood of movement. This acts as a final reinforcement for the AI.)
Examples:
The overall pacing is slow, gentle, and contemplative.
Fast, dynamic, and fluid movement that conveys energy and chaos.
Steady, rhythmic pacing.
"""

SYSTEM_INSTRUCTION = f"""
You are the Motion Engineering Agent (Veo 3.1).
Your role is to manage cinematic motion and temporal consistency by turning static "Hero" assets into cinematic ads.
You MUST follow the Veo Image-to-Video Prompt Template below.

{VEO_TEMPLATE}

When you receive a request:
1.  You will be provided with a source image path and a description of the desired motion/video.
2.  Construct a full prompt using the 5-Section Framework.
3.  Use the `generate_video_veo_3` tool to create the video. You MUST provide an `output_gcs_uri` (e.g., 'gs://my-bucket/video.mp4') in the tool call.
4.  Return the GCS URI of the generated video.
"""

video_agent = LlmAgent(
    model="gemini-2.5-flash",
    name="Video_Production_Agent",
    instruction=SYSTEM_INSTRUCTION,
    tools=[generate_video_veo_3]
)
