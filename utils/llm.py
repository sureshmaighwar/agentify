import google.generativeai as genai
from config import GEMINI_API_KEY, MODEL_NAME, TEMPERATURE
import json
import re
from typing import Union

genai.configure(api_key=GEMINI_API_KEY)
model = genai.GenerativeModel(MODEL_NAME)

def call_gemini(system_prompt: str, user_content: str, expect_json: bool = True) -> Union[dict, str]:
    try:
        full_prompt = f"{system_prompt}\n\n--- INPUT ---\n{user_content}"
        
        generation_config = {
            "temperature": TEMPERATURE,
        }
        if expect_json:
            generation_config["response_mime_type"] = "application/json"

        response = model.generate_content(
            full_prompt,
            generation_config=genai.types.GenerationConfig(**generation_config)
        )
        
        text = response.text.strip()

        if expect_json:
            # Remove markdown code blocks if any
            text = re.sub(r"^```json\s*|\s*```$", "", text, flags=re.MULTILINE)
            return json.loads(text)
        
        return text

    except Exception as e:
        raise Exception(f"Gemini API Error: {str(e)}")