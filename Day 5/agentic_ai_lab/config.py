import os
from dotenv import load_dotenv

load_dotenv()

AI_PROVIDER = "openai"

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
OPENAI_MODEL = os.getenv("OPENAI_MODEL")

print("Provider:", AI_PROVIDER)
print("OpenAI API Key configured:", bool(OPENAI_API_KEY))
print("OpenAI Model:", OPENAI_MODEL)
print("OpenAI Model configured:", bool(OPENAI_MODEL))