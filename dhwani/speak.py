import platform
import subprocess
import sys


def speak(text):
    system = platform.system()
    if system == "Darwin":
        subprocess.run(["say", text], check=False)
    elif system == "Windows":
        quoted = text.replace("'", "''")
        script = (
            "Add-Type -AssemblyName System.Speech; "
            f"(New-Object System.Speech.Synthesis.SpeechSynthesizer).Speak('{quoted}')"
        )
        subprocess.run(["powershell", "-Command", script], check=False)
    else:
        subprocess.run(["espeak", text], check=False)


if __name__ == "__main__":
    speak(" ".join(sys.argv[1:]) or "Hello from Dhwani")
