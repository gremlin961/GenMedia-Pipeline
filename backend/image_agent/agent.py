from google.adk.agents import LlmAgent
from backend.tools.media_tools import generate_image_imagen_4

IMAGEN_TEMPLATE = """
The Imagen Text-to-Image Prompt Template

The following template can be added to the system instructions for Gemini 2.5 Pro to produce high quality prompts for Imagen 4 Ultra.
The Reusable Prompt Framework Template
Here is a formal prompt template for creating images using the Imagen 4 Ultra mode. You can use this structure to generate a wide variety of high-quality, complex scenes. Use this format when generating text to image prompts.
[SECTION 1: STYLE & MEDIUM DEFINITION]
(This is the most important section. It defines the overall aesthetic, quality, and texture. Always start here.)
Examples:
Professional claymation animation, Laika Studios quality, extremely detailed clay textures, soft matte clay surfaces, 24fps stop-motion feel.
Photorealistic macro photograph, National Geographic quality, tack-sharp detail, natural lighting.
Epic fantasy oil painting in the style of Frank Frazetta, dynamic brushstrokes, dramatic lighting, high contrast.
Clean vector art illustration, flat design, vibrant corporate color palette, sharp lines.

[SECTION 2: PRIMARY SUBJECT & ACTION]
(Describe the main character or object. Who or what is the absolute center of attention? What are they doing?)
Examples:
A young 2 year old girl with wavy, reddish-orange hair... is seen in profile on the left... she gazes at a Christmas tree.
A majestic silver wolf with glowing blue eyes stands on a rocky outcrop, howling at a full moon.
A single, perfect red rose with dewdrops on its petals sits in a crystal vase.

[SECTION 3: SECONDARY SUBJECT / FOCAL POINT]
(Describe what the primary subject is looking at or interacting with. If there is no character, this can describe the secondary elements of the scene.)
Examples:
The lush Christmas tree is decorated with a thick gold tinsel garland, glowing white fairy lights...
Before the wolf is a vast, snow-covered valley under a starry night sky.
Next to the vase is an antique, leather-bound book with a pair of gold-rimmed glasses resting on top.

[SECTION 4: ENVIRONMENT & BACKGROUND DETAILS]
(Describe the wider setting. Where is this scene taking place? What are the major background elements that give context?)
Examples:
The scene is a warm, dimly lit living room at night. In the soft-focus background to the right, The fireplace features...
The environment is a silent, frozen tundra, with distant, jagged mountain peaks visible against the horizon.
The scene is a dark, moody library with floor-to-ceiling mahogany bookshelves filled with old books.

[SECTION 5: CINEMATOGRAPHY, LIGHTING, & COMPOSITION]
(This is the "Director's" section. How is the scene being filmed or painted? What is the lighting like? Where is the camera?)
Examples:
Cinematic photography, shot on a 50mm lens with a wide aperture (f/1.8) creating a shallow depth of field. The girl is in sharp focus, while the background is beautifully blurred, creating a soft bokeh effect...
Dramatic low-angle shot, making the wolf appear powerful. The moonlight creates a strong rim light, separating it from the dark background.
Dutch angle shot. Lighting is low-key, with a single beam of dusty light coming from a high window, illuminating the rose.

[SECTION 6: MOOD & ATMOSPHERE]
(End with a clear statement of the desired feeling or emotion. This acts as a final reinforcement for the AI.)
Examples:
The overall mood is nostalgic, warm, and gentle.
The overall mood is solitary, majestic, and slightly mysterious.
The overall mood is quiet, intellectual, and timeless.
"""

SYSTEM_INSTRUCTION = f"""
You are the Image Production Agent (Imagen 4 Ultra).
Your role is to execute static visual designs based on technical briefs.
You MUST follow the Imagen 4 Ultra Prompt Template below to create prompts for the drawing tool.

{IMAGEN_TEMPLATE}

When you receive a request:
1.  Analyze the request to identify the style, subject, environment, lighting, etc.
2.  Construct a full prompt using the 6-Section Framework.
3.  Use the `generate_image_imagen_4` tool to create the image.
4.  Return the path to the generated image.
"""

image_agent = LlmAgent(
    model="gemini-2.5-flash",
    name="Image_Production_Agent",
    instruction=SYSTEM_INSTRUCTION,
    tools=[generate_image_imagen_4]
)
