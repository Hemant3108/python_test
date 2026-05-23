import os
import time
from datetime import datetime
os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = r"C:\Drive-D\vernal-shine-449701-s2-296e2e33f2aa.json"

from google.cloud import language_v1, texttospeech
from playsound import playsound

def analyze_sentiment(text):
    client = language_v1.LanguageServiceClient()
    document = language_v1.Document(
        content=text, 
        type_=language_v1.Document.Type.PLAIN_TEXT
    )
    return client.analyze_sentiment(document=document).document_sentiment

def get_voice_style(score):
    if score > 0.7:
        return {"pitch": 2, "rate": 0.9, "voice": "en-US-Wavenet-F", "emotion": "ecstatic"}
    elif score > 0.3:
        return {"pitch": 1.4, "rate": 0.84, "voice": "en-US-Standard-J", "emotion": "happy"}
    elif score < -0.7:
        return {"pitch": -2, "rate": 0.82, "voice": "en-US-Wavenet-A", "emotion": "angry"}
    elif score < -0.3:
        return {"pitch": -1.4, "rate": 0.79, "voice": "en-US-Wavenet-D", "emotion": "sad"}
    else:
        return {"pitch": 0, "rate": 0.83, "voice": "en-US-Standard-B", "emotion": "neutral"}

def synthesize_speech(text):
    sentiment = analyze_sentiment(text)
    style = get_voice_style(sentiment.score)
    
    client = texttospeech.TextToSpeechClient()
    
    ssml = f"""<speak><prosody pitch="{style['pitch']}st" rate="{style['rate']}">{text}</prosody></speak>"""
    
    response = client.synthesize_speech(
        input=texttospeech.SynthesisInput(ssml=ssml),
        voice=texttospeech.VoiceSelectionParams(
            language_code="en-US",
            name=style['voice']
        ),
        audio_config=texttospeech.AudioConfig(
            audio_encoding=texttospeech.AudioEncoding.MP3
        )
    )
    
    output_file = os.path.abspath(f"audio_{datetime.now().strftime('%Y%m%d_%H%M%S')}.mp3")
    
    with open(output_file, "wb") as f:
        f.write(response.audio_content)
    
    print(f"\nGenerated '{output_file}' with {style['emotion']} emotion!")
    return output_file

if __name__ == "__main__":
    print("Enter your text (press Enter twice to submit):")
    lines = []
    while True:
        try:
            line = input()
            if line == "" and lines:
                # Remove the final empty line from the input sequence
                if lines[-1] == "":
                    lines.pop()
                break
            lines.append(line)
        except EOFError:
            break
    
    text = "\n".join(lines).strip()
    
    if not text:
        print("Error: No text provided!")
        exit(1)
    
    audio_file = synthesize_speech(text)
    time.sleep(0.5)  # Ensure file is fully written
    playsound(audio_file)