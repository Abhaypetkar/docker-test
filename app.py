import os
import requests

# ==========================================================
# CONFIG
# ==========================================================

API_KEY = os.getenv("ELEVENLABS_API_KEY")

if not API_KEY:
    raise Exception("ELEVENLABS_API_KEY environment variable not found.")

REFERENCE_AUDIO = "prompts/HIN_F_NEUTRAL_00001.wav"

VOICE_NAME = "TestClone"

TEXT = """
मैंने तुम्हारा क्या बिगाड़ा था...?
"""

OUTPUT_DIR = "outputs"
OUTPUT_FILE = os.path.join(OUTPUT_DIR, "output.mp3")

MODEL_ID = "eleven_multilingual_v2"

BASE_URL = "https://api.elevenlabs.io/v1"

HEADERS = {
    "xi-api-key": API_KEY
}

os.makedirs(OUTPUT_DIR, exist_ok=True)


# ==========================================================
# Create Voice Clone
# ==========================================================

def create_clone():

    print("Uploading reference audio...")

    with open(REFERENCE_AUDIO, "rb") as f:

        files = [
            (
                "files",
                (
                    os.path.basename(REFERENCE_AUDIO),
                    f,
                    "audio/wav"
                )
            )
        ]

        data = {
            "name": VOICE_NAME,
            "description": "Created from Docker Container"
        }

        response = requests.post(
            BASE_URL + "/voices/add",
            headers=HEADERS,
            files=files,
            data=data,
            timeout=300
        )

    if response.status_code != 200:
        print(response.text)
        raise Exception("Voice creation failed")

    voice_id = response.json()["voice_id"]

    print("Voice Created")
    print("Voice ID:", voice_id)

    return voice_id


# ==========================================================
# Generate Speech
# ==========================================================

def generate_speech(voice_id):

    print("Generating speech...")

    url = BASE_URL + f"/text-to-speech/{voice_id}"

    headers = {
        "xi-api-key": API_KEY,
        "Content-Type": "application/json"
    }

    payload = {
        "text": TEXT,
        "model_id": MODEL_ID,
        "voice_settings": {
            "stability": 0.35,
            "similarity_boost": 0.85,
            "style": 0.60,
            "use_speaker_boost": True
        }
    }

    response = requests.post(
        url,
        headers=headers,
        json=payload,
        stream=True,
        timeout=300
    )

    if response.status_code != 200:
        print(response.text)
        raise Exception("Speech generation failed")

    with open(OUTPUT_FILE, "wb") as f:
        for chunk in response.iter_content(chunk_size=4096):
            if chunk:
                f.write(chunk)

    print("Speech saved to:", OUTPUT_FILE)


# ==========================================================
# Delete Clone
# ==========================================================

def delete_clone(voice_id):

    print("Deleting clone...")

    response = requests.delete(
        BASE_URL + f"/voices/{voice_id}",
        headers=HEADERS
    )

    if response.status_code == 200:
        print("Clone deleted successfully.")
    else:
        print("Delete failed.")
        print(response.text)


# ==========================================================
# Main
# ==========================================================

def main():

    voice_id = None

    try:
        voice_id = create_clone()
        generate_speech(voice_id)

    finally:
        if voice_id:
            delete_clone(voice_id)


if __name__ == "__main__":
    main()