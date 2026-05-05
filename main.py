import speech_recognition as sr
import pyttsx3
import webbrowser
import datetime
import os
import re
import threading
import queue
from config import API_KEY
from google import genai
from google.genai import types

# Add this near other imports usage
__all__ = ["listen", "process_command", "say_intro", "stop_speaking"]

# Initialize TTS engine
engine = pyttsx3.init()

# Queue for speech
tts_queue = queue.Queue()

def speak_worker():
    while True:
        text = tts_queue.get()
        if text is None:
            break

        try:
            engine.say(text)
            engine.runAndWait()
        except Exception as e:
            print(f"TTS Error: {e}")
        finally:
            tts_queue.task_done()
            
tts_thread = threading.Thread(target=speak_worker, daemon=True)
tts_thread.start()

def say(text):
    if text and text.strip():
        tts_queue.put(text.strip())

def wait_for_tts_to_finish():
    tts_queue.join()

def listen():
    recognizer = sr.Recognizer()
    with sr.Microphone() as source:
        print("Adjusting for background noise...")
        recognizer.adjust_for_ambient_noise(source, duration=1)
        print("Listening...")
        audio = recognizer.listen(source)
        try:
            text = recognizer.recognize_google(audio, language='en-IN')
            print(f"You said: {text}")
            return text.strip()
        except sr.UnknownValueError:
            print("Sorry, I did not understand that.")
            return None
        except sr.RequestError as e:
            print(f"Could not request results; {e}")
            return None

def open_website(site_name):
    if not site_name.startswith("http"):
        if "." not in site_name:
            site_name += ".com"
        site_name = f"https://{site_name}"
    try:
        webbrowser.open(site_name)
        say(f"Opening {site_name} boss")
    except Exception as e:
        print(f"Error opening website: {e}")
        say("Sorry, I couldn't open that website boss.")

def search_google(query):
    url = f"https://www.google.com/search?q={query}"
    webbrowser.open(url)
    say(f"Searching Google for {query}")

def open_app(app_name):
    app_map = {
        "calculator": "calc.exe",
        "notepad": "notepad.exe",
        "paint": "mspaint.exe",
        "file explorer": "explorer.exe",
        "explorer": "explorer.exe",
        "task manager": "taskmgr.exe",
        "control panel": "control.exe",
        "command prompt": "cmd.exe",
        "terminal": "wt.exe",
        "word": "winword.exe",
        "excel": "excel.exe",
        "powerpoint": "powerpnt.exe",
        "camera": "microsoft.windows.camera:",
        "settings": "ms-settings:",
        "clock": "ms-clock:",
        "calendar": "outlookcal:",
        "spotify": "spotify.exe",
        "chrome": "chrome.exe",
        "firefox": "firefox.exe",
        "edge": "msedge.exe",
        "vs code": "code.exe",
        "discord": "discord.exe",
    }
    key = app_name.lower().strip()
    exe = app_map.get(key)
    if exe:
        try:
            os.startfile(exe)
            say(f"Opening {app_name}, boss.")
        except Exception:
            try:
                import subprocess
                subprocess.Popen(exe)
                say(f"Opening {app_name}, boss.")
            except Exception as e:
                say(f"Sorry boss, I couldn't open {app_name}.")
                print(f"App open error: {e}")
    else:
        say(f"Sorry boss, I don't know how to open {app_name}.")

def stop_speaking():
    """Immediately stop all speech and clear queue."""
    try:
        # Clear queue
        while not tts_queue.empty():
            tts_queue.get_nowait()
            tts_queue.task_done()
    except:
        pass

    try:
        engine.stop()  # 🔥 THIS is the key
    except:
        pass



def extract_keywords(prompt):
    stopwords = {"the", "is", "a", "an", "of", "on", "for", "to", "and", "in", "i", "me", "with", "how", "what", "you", "explain", "tell", "using", "your", "my", "that", "this", "it", "are", "was", "be", "as", "at", "by", "if", "but", "or", "so", "knowledge"}
    words = prompt.lower().split()
    keywords = [word for word in words if word not in stopwords and len(word) > 2]
    return "_".join(keywords[:5])

def ai(prompt):
    folder_path = "studioaiprompt"
    os.makedirs(folder_path, exist_ok=True)
    raw_name = extract_keywords(prompt)
    safe_name = re.sub(r'[^a-zA-Z0-9_]', '', raw_name)
    if not safe_name:
        safe_name = "prompt"
    filename = os.path.join(folder_path, f"{safe_name}.txt")
    with open(filename, "w", encoding="utf-8") as file:
        file.write(f"Prompt:\n{prompt}\n\nResponse:\n")
    client = genai.Client(api_key=API_KEY)
    model = "gemma-3n-e2b-it"
    contents = [
        types.Content(role="user", parts=[types.Part.from_text(text="Hey, help me with this..")]),
        types.Content(role="model", parts=[types.Part.from_text(text="Hey there! I'm ready to help. Just tell me...")]),
        types.Content(role="user", parts=[types.Part.from_text(text=prompt)]),
    ]
    config = types.GenerateContentConfig(response_mime_type="text/plain")
    with open(filename, "a", encoding="utf-8") as file:
        for chunk in client.models.generate_content_stream(model=model, contents=contents, config=config):
            if chunk.text:
                file.write(chunk.text)
    say("Response completed, boss. You can give me the next task.")

def chat(prompt, on_response=None):
    say("Sure, I can help with that. Please wait a moment.")
    client = genai.Client(api_key=API_KEY)
    model = "gemma-3n-e2b-it"
    contents = [types.Content(role="user", parts=[types.Part.from_text(text=prompt)])]
    config = types.GenerateContentConfig(response_mime_type="text/plain")
    full_response = ""
    try:
        for chunk in client.models.generate_content_stream(model=model, contents=contents, config=config):
            if chunk.text:
                full_response += chunk.text

        # Send text to GUI immediately
        if on_response:
            on_response(full_response)

        # Then speak
        say("Here is the response, boss.")
        sentences = [s.strip() for s in full_response.split(". ") if s.strip()]
        for sentence in sentences:
            say(sentence)
        wait_for_tts_to_finish()

    except Exception as e:
        print(f"Error during chat: {e}")
        full_response = "Sorry, I couldn't process that request."
        say(full_response)
        if on_response:
            on_response(full_response)

    return full_response

def process_command(cmd, on_response=None):
    """Unified command processor for both voice and text input."""
    cmd = cmd.lower().strip()

    if "exit" in cmd or "quit" in cmd:
        say("Bye Boss, see you soon!")
        if on_response:
            on_response("Goodbye, Boss!")
        return "exit"

    elif "open" in cmd:
        app_keywords = ["calculator", "notepad", "paint", "file explorer", "explorer",
                        "task manager", "terminal", "word", "excel", "powerpoint",
                        "camera", "settings", "clock", "calendar", "spotify",
                        "chrome", "firefox", "edge", "vs code", "discord", "command prompt"]
        matched_app = next((app for app in app_keywords if app in cmd), None)
        if matched_app:
            open_app(matched_app)
            result = f"Opening {matched_app}."
        else:
            words = cmd.split()
            try:
                site_index = words.index("open") + 1
                if site_index < len(words):
                    site = words[site_index]
                    open_website(site)
                    result = f"Opening {site}."
                else:
                    result = "Please specify what to open."
            except ValueError:
                result = "Could not understand what to open."
        if on_response:
            on_response(result)
        return result

    elif "search" in cmd:
        query = cmd.replace("search", "").strip()
        if query:
            search_google(query)
            result = f"Searching for: {query}"
        else:
            result = "Please specify what to search."
            say(result)
        if on_response:
            on_response(result)
        return result

    elif "time" in cmd:
        current_time = datetime.datetime.now().strftime("%I:%M %p")
        result = f"The current time is {current_time}."
        say(result)
        if on_response:
            on_response(result)
        return result

    elif "date" in cmd:
        current_date = datetime.datetime.now().strftime("%B %d, %Y")
        result = f"Today's date is {current_date}."
        say(result)
        if on_response:
            on_response(result)
        return result

    elif "using your knowledge" in cmd or "ai mode" in cmd:
        ai(prompt=cmd)
        result = "Response saved to studioaiprompt folder."
        if on_response:
            on_response(result)
        return result

    else:
        return chat(cmd, on_response=on_response)

def say_intro():
    say("Hello, I am Pumpkin A I. How can I assist you today boss?")
    print("PumpkinAI is running...")

if __name__ == "__main__":
    say_intro()
    try:
        while True:
            command = listen()
            if command:
                result = process_command(command)
                if result == "exit":
                
                    break
            else:
                say("Please try again.")
    except KeyboardInterrupt:
        say("Goodbye!")
        print("\nPumpkinAI has stopped.")