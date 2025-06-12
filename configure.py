import os
from dotenv import load_dotenv

# Check if the .env file exists before loading
if os.path.exists(".env"):
    load_dotenv()
else:
    print("Warning: .env file not found! Using system environment variables.")

# Get the Hugging Face API key securely
HUGGING_FACE_API_KEY = os.getenv("HUGGING_FACE_API_KEY")

if not HUGGING_FACE_API_KEY:
    print("Error: Hugging Face API key is missing! Please set it in the environment variables or .env file.")
    exit(1)