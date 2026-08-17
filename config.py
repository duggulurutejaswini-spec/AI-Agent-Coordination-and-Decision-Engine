import os
import sys
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise ValueError("GEMINI_API_KEY not found in .env file")

print("=" * 50)
print("Gemini API Key Loaded Successfully")
print("Key Length:", len(API_KEY))
print("=" * 50)

# LangChain Gemini LLM
llm = ChatGoogleGenerativeAI(
    model="gemini-3.7-flash",
    google_api_key=API_KEY,
    temperature=0,
    max_retries=1,
    request_timeout=10
)