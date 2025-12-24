import os
from groq import Groq
from dotenv import load_dotenv

load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

async def transcribe_audio_groq(audio_path: str) -> str:
    print(f"Transcribing: {audio_path}")
    try:
        with open(audio_path, "rb") as audio_file:
            transcript = client.audio.transcriptions.create(
                file=audio_file,
                model="whisper-large-v3-turbo",
                language="en"
            )
        text = transcript.text
        print(f"✓ Transcribed: {text}")
        return text
    except Exception as e:
        print(f"✗ Error: {e}")
        return "Sorry, I couldn't understand that."
