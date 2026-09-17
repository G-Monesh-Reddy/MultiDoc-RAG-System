from google import genai
import os
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("GOOGLE_API_KEY")

if not api_key:
    raise Exception("API KEY NOT FOUND")

client = genai.Client(api_key=api_key)

models = client.models.list()

for model in models:
    print("Name:", model.name)