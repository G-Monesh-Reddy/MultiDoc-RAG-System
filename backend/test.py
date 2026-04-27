import google.generativeai as genai
import os
from dotenv import load_dotenv

# 🔥 Load .env file
load_dotenv()

api_key = os.getenv("GOOGLE_API_KEY")

if not api_key:
    raise Exception("API KEY NOT FOUND")

genai.configure(api_key=api_key)

models = genai.list_models()

for m in models:
    print("Name:", m.name)
    print("Supported methods:", m.supported_generation_methods)
    print("-" * 50)