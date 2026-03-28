"""
tts_engine.py — Feature 4: Audio Morning Briefing
Converts textual analysis to speech (MP3) using gTTS so judges can listen to the briefing.
"""

from gtts import gTTS
import os

AUDIO_FILE_PATH = "briefing_temp.mp3"

def generate_audio_briefing(ticker: str, trend: str, action: str, summary: str) -> str:
    """
    Generates an MP3 audio briefing from the textual summary.
    Returns the file path to the generated MP3.
    """
    try:
        # Construct a natural-sounding broadcast script
        clean_action = action.replace("📈", "").replace("🛑", "").replace("⏸️", "").split("—")[0].strip()
        script = f"Good morning from Signal X. Here is your institutional briefing for {ticker}. "
        script += f"The current technical trend is {trend}. "
        script += f"Based on our models, the recommended action today is {clean_action}. "
        script += f"Further summary: {summary}"
        
        # Generate speech
        tts = gTTS(text=script, lang='en', tld='co.uk', slow=False) # British accent sounds more professional
        tts.save(AUDIO_FILE_PATH)
        return AUDIO_FILE_PATH
    except Exception as e:
        print(f"TTS Engine Error: {e}")
        return ""
