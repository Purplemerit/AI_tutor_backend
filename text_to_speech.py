import os
import uuid
from gtts import gTTS

async def synthesize_speech_gtts(text: str) -> str:
    print(f"Synthesizing speech (length: {len(text)})")
    try:
        tts = gTTS(text=text, lang='en', slow=False)
        filename = f"audio_{uuid.uuid4()}.mp3"
        audio_path = f"static/audio/{filename}"
        
        os.makedirs("static/audio", exist_ok=True)
        tts.save(audio_path)
        
        print(f"✓ Audio saved: {filename}")
        return filename
    except Exception as e:
        print(f"✗ Error: {e}")
        return ""
