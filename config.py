import os
from dotenv import load_dotenv

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
MODEL_NAME = "gemini-2.5-flash"
MAX_REVISIONS = 2
TEMPERATURE = 0.25
DATA_DIR = "data/sessions"