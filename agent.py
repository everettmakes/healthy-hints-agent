import io
from pathlib import Path
from google.cloud import storage, vision
from google.adk.agents.llm_agent import Agent

BUCKET_NAME = "healthy-hints-bucket-kolkata-kickstart"
IMAGES_DIR = Path(__file__).parent / "images"


def upload_image(image_name: str) -> str:
    """Uploads an ingredients photo to Cloud Storage.

    Args:
        image_name: The file name in the images folder, e.g. "salad.jpg" or "cake.jpg".
    """
    path = IMAGES_DIR / image_name
    if not path.exists():
        return f"Image '{image_name}' not found. Available: salad.jpg, cake.jpg"
    bucket = storage.Client().bucket(BUCKET_NAME)
    bucket.blob(image_name).upload_from_filename(str(path))
    return f"Uploaded to gs://{BUCKET_NAME}/{image_name}"


def read_ingredients(image_name: str) -> str:
    """Reads the ingredients text on a photo using OCR.

    Args:
        image_name: The file name in the images folder, e.g. "salad.jpg" or "cake.jpg".
    """
    path = IMAGES_DIR / image_name
    if not path.exists():
        return f"Image '{image_name}' not found. Available: salad.jpg, cake.jpg"
    with io.open(path, "rb") as f:
        content = f.read()
    response = vision.ImageAnnotatorClient().text_detection(
        image=vision.Image(content=content)
    )
    texts = response.text_annotations
    if not texts:
        return "No text found in the image."
    return texts[0].description


root_agent = Agent(
    model="gemini-3.5-flash",
    name="healthy_hints_agent",
    description="Uploads an ingredients photo, reads it, and says if each ingredient is healthy.",
    instruction=(
        "The user will ask about 'salad' or 'cake'. Map this to 'salad.jpg' or 'cake.jpg'. "
        "First call `upload_image` with that name. Then call `read_ingredients` with the same name. "
        "Then, for each ingredient, say in one line whether it is healthy."
    ),
    tools=[upload_image, read_ingredients],
)