import google.generativeai as genai
from django.conf import settings
import json
import PIL.Image

def analyze_crop_disease(image_file, crop_name, categories_list):
    """
    Sends image to Gemini and returns structured JSON data:
    {
        "disease_en": "English Name",
        "disease_bn": "Bengali Name",
        "confidence": 95.5,
        "solution": "Solution in Bengali..."
    }
    """
    try:
        if not settings.GEMINI_API_KEY:
            return None

        genai.configure(api_key=settings.GEMINI_API_KEY)
        model = genai.GenerativeModel('gemini-2.5-flash-lite') # Use Flash for speed/cost

        # Load image
        img = PIL.Image.open(image_file)

        # Construct the Prompt
        categories_str = ", ".join(categories_list)
        
        prompt = (
            f"You are an agricultural AI expert. I will provide an image of a {crop_name} leaf. "
            f"Analyze the image specifically looking for these categories: [{categories_str}]. "
            "Return a strictly valid JSON object with the following keys:\n"
            "- 'disease_en': The detected disease name in English from the list (or 'Healthy').\n"
            "- 'disease_bn': The disease name translated to Bengali.\n"
            "- 'confidence': A number between 0 and 100 representing confidence percentage (estimate it based on visual clarity).\n"
            "- 'solution': A detailed solution in Bengali, including suggested medicine names (Insecticides/Fungicides) if applicable.\n\n"
            "Do NOT use Markdown formatting. Return ONLY the JSON string."
        )

        # Generate Response
        response = model.generate_content([prompt, img])
        
        # Clean response text (remove ```json ... ``` if present)
        response_text = response.text.strip()
        if response_text.startswith("```json"):
            response_text = response_text[7:]
        if response_text.endswith("```"):
            response_text = response_text[:-3]

        return json.loads(response_text)

    except Exception as e:
        print(f"Gemini Service Error: {e}")
        return None