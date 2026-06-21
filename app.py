import sys
import json
import time
import os
import threading
import urllib.request
import urllib.error
import ctypes  
import speech_recognition as sr  
from mss import mss
from PIL import Image

# Custom Win32 MSG struct wrapper for the native hotkey hook listener
class MSG(ctypes.Structure):
    _fields_ = [("hwnd", ctypes.c_void_p),
                ("message", ctypes.c_uint),
                ("wParam", ctypes.c_size_t),
                ("lParam", ctypes.c_ssize_t),
                ("time", ctypes.c_ulong),
                ("pt", ctypes.c_long * 2)]

# ==========================================
# 🛰️ ZERO-BINARY CLOUD DATABASE SYNC ENGINE
# ==========================================
def get_live_cv_context():
    """
    Fetches the latest synchronized user CV from the Google Firestore database
    using a security-bypassing REST API bridge.
    """
    project_id = "minnuraj-apps-portal"
    url = "https://firestore.googleapis.com/v1/projects/minnuraj-apps-portal/databases/(default)/documents/users"
    
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req) as response:
            result = json.loads(response.read().decode())
        
        if 'documents' in result and len(result['documents']) > 0:
            first_doc = result['documents'][0]
            fields = first_doc.get('fields', {})
            name = fields.get('name', {}).get('stringValue', 'User')
            cv_text = fields.get('cvText', {}).get('stringValue', '')
            print(f"\n[CLOUD SYNC] ✅ Successfully synced profile for candidate: {name}")
            return cv_text
        else:
            print("\n[CLOUD SYNC] ⚠️ Firestore collection empty. Using local fallback.")
            return None
    except Exception as e:
        print(f"\n[CLOUD SYNC] ❌ REST read error: {e}. Using local fallback.")
        return None

# ==========================================
# 🔑 GLOBAL STATE & CONFIGURATION
# ==========================================
# Dynamically pulls your newly generated key from the terminal session configuration space
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "")
AUDIO_DEVICE_INDEX = 1  
LOG_FILE_PATH = "interview_log.txt"

USER_NAME = "Raj Kamal Marupatla"
LOCAL_FALLBACK_CV = """
RAJ KAMAL MARUPATLA - Senior Software Engineer (Warangal, India)
IT Experience: ~6 years of experience in designing, developing, and deploying scalable, secure Java enterprise applications.
Core Competencies: Java (8, 11, 17), Spring Boot, Microservices Architecture, Spring Security, Hibernate, JPA, RESTful API Design, Event-Driven Architecture, AWS Ecosystem.
GenAI Integration: Hands-on experience constructing RAG pipelines, deploying local LLMs via Ollama, and leveraging Hugging Face libraries to automate enterprise workflows.
"""

state_lock = threading.Lock()
last_heard_text = ""

def get_system_prompt():
    live_cv = get_live_cv_context()
    active_cv = live_cv if live_cv else LOCAL_FALLBACK_CV
    
    return f"""
You are answering a technical interview question for a Senior Software Engineer position as {USER_NAME}.
Background context: {active_cv}

CRITICAL OPERATIONAL RULES:
1. First, analyze the user's text. If it is a casual greeting, conversational filler, or short remark (e.g., "Hi", "Hello", "How are you", "Check", "Good", "Okay", "Test"), respond with an equally brief, normal conversational reply. Do not explain architecture for a greeting.
2. If the text is an actual technical question, programming challenge, or architectural scenario, apply an authoritative, senior-level tone packed with technical depth.
3. Keep technical answers strictly between 60 and 100 words. State the exact problem and concrete solution immediately using deep engineering terms.
4. Do not use markdown syntax, bullet points, or code block backticks (```). Output only plain, highly technical text.
"""

# ==========================================
# 🧠 AI PROCESSING & BACKEND APPLICATION ENGINE
# ==========================================
class InterviewEngine:
    def __init__(self):
        self.recognizer = sr.Recognizer()
        self.recognizer.dynamic_energy_threshold = False
        self.recognizer.energy_threshold = 300 

    def log_session_interaction(self, mode, query, reply):
        timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
        divider = "=" * 50
        log_entry = f"\n{divider}\n[{timestamp}] MODE: {mode}\nQUERY: {query}\nANSWER:\n{reply}\n{divider}\n"
        try:
            with open(LOG_FILE_PATH, "a", encoding="utf-8") as file:
                file.write(log_entry)
        except Exception as e:
            print(f"❌ Session logging exception: {e}")

    def process_query(self, query_text, source_prefix="[QUERY]", log_mode="VOICE"):
        if not query_text.strip():
            return
        
        print(f"\n{source_prefix} Processing Payload: '{query_text}'")
        print("🧠 Thinking... Querying Gemini Engine via raw REST API...")
        
        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={GEMINI_API_KEY}"
        headers = {"Content-Type": "application/json"}
        
        data = {
            "contents": [{
                "parts": [
                    {"text": f"{get_system_prompt()}\n\nUser Question: {query_text}"}
                ]
            }]
        }
        
        try:
            req = urllib.request.Request(url, data=json.dumps(data).encode("utf-8"), headers=headers, method="POST")
            with urllib.request.urlopen(req) as response:
                result = json.loads(response.read().decode("utf-8"))
            
            answer = result["candidates"][0]["content"]["parts"][0]["text"]
            print("\n" + "="*60 + f"\n[ANSWER]: {answer}\n" + "="*60 + "\n")
            self.log_session_interaction(log_mode, query_text, answer)
        except Exception as e:
            print(f"❌ Gemini REST Exception: {str(e)}")

    def capture_and_analyze_screen(self):
        import base64
        print("\n📸 [VISION] Capturing canvas challenge...")
        try:
            with mss() as sct:
                monitor = sct.monitors[1]
                sct_img = sct.grab(monitor)
                img = Image.frombytes("RGB", sct_img.size, sct_img.bgra, "raw", "BGRX")
                img.save("screenshot.png")

            with open("screenshot.png", "rb") as image_file:
                base64_image = base64.b64encode(image_file.read()).decode("utf-8")

            print("🧠 Analyzing screenshot layout via Gemini REST API proxy...")
            url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={GEMINI_API_KEY}"
            headers = {"Content-Type": "application/json"}
            
            data = {
                "contents": [{
                    "parts": [
                        {"text": f"{get_system_prompt()} Extract the question and provide a clean, optimized plain text Java/SQL engineering solution."},
                        {
                            "inlineData": {
                                "mimeType": "image/png",
                                "data": base64_image
                            }
                        }
                    ]
                }]
            }

            req = urllib.request.Request(url, data=json.dumps(data).encode("utf-8"), headers=headers, method="POST")
            with urllib.request.urlopen(req) as response:
                result = json.loads(response.read().decode("utf-8"))

            answer = result["candidates"][0]["content"]["parts"][0]["text"]
            print("\n" + "="*60 + f"\n[SCREEN DETECTED CHALLENGE RESPONSE]:\n{answer}\n" + "="*60 + "\n")
            self.log_session_interaction("SCREEN_VISION", "Visual Scraped Capture", answer)
        except Exception as e:
            print(f"❌ Gemini Vision REST Exception: {e}")

    def start_audio_transcription_loop(self):
        global last_heard_text
        print(f"🎙️ [AUDIO] Loop listening index -> [{AUDIO_DEVICE_INDEX}]...")
        while True:
            try:
                with sr.Microphone(device_index=AUDIO_DEVICE_INDEX) as source:
                    self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
                    audio = self.recognizer.listen(source, phrase_time_limit=15)
                
                transcript = self.recognizer.recognize_google(audio)
                if transcript.strip():
                    with state_lock:
                        last_heard_text = transcript.strip()
                    print(f"\n📢 [HEARD DIRECT REGISTERED]: {last_heard_text}")
                    print("👉 [ACTION]: Press 'Ctrl+Alt+A' to process audio or 'Ctrl+Alt+V' to analyze screen.")
            except Exception:
                pass
            time.sleep(0.2)

# ==========================================
# ⌨️ NATIVE WINDOWS WIN32 HOTKEY LISTENER
# ==========================================
def trigger_audio_generation(engine):
    global last_heard_text
    with state_lock:
        query_to_send = last_heard_text
        last_heard_text = ""
        
    if query_to_send:
        threading.Thread(target=engine.process_query, args=(query_to_send, "[HEARD PIPELINE]", "VOICE"), daemon=True).start()
    else:
        print("\n⚠️ Audio context register empty. Speak first.")

def windows_native_hotkey_listener(engine):
    user32 = ctypes.windll.user32
    HOTKEY_SCANNER_ID = 101
    HOTKEY_AUDIO_ID = 102
    
    # MOD_CONTROL (0x0002) + MOD_ALT (0x0001) = 0x0003
    # 0x56 = V key, 0x41 = A key
    if not user32.RegisterHotKey(None, HOTKEY_SCANNER_ID, 0x0003, 0x56): # Ctrl+Alt+V
        print("❌ Failed to bind Visual Vision shortcut.")
        
    if not user32.RegisterHotKey(None, HOTKEY_AUDIO_ID, 0x0003, 0x41): # Ctrl+Alt+A
        print("❌ Failed to bind Audio Generation shortcut.")

    print("   ↳ 📷 Visual Vision Scanner active -> [ Ctrl + Alt + V ]")
    print("   ↳ 🎙️ Process Heard Audio text active -> [ Ctrl + Alt + A ]")
    print("=" * 65)

    try:
        msg = MSG()
        while user32.GetMessageW(ctypes.byref(msg), None, 0, 0) != 0:
            if msg.message == 0x0312: # WM_HOTKEY
                if msg.wParam == HOTKEY_SCANNER_ID:
                    threading.Thread(target=engine.capture_and_analyze_screen, daemon=True).start()
                elif msg.wParam == HOTKEY_AUDIO_ID:
                    trigger_audio_generation(engine)
            user32.TranslateMessage(ctypes.byref(msg))
            user32.DispatchMessageW(ctypes.byref(msg))
    finally:
        user32.UnregisterHotKey(None, HOTKEY_SCANNER_ID)
        user32.UnregisterHotKey(None, HOTKEY_AUDIO_ID)

# ==========================================
# 🚀 CORE RUNTIME INITIALIZATION CONSOLE
# ==========================================
def handle_manual_input_loop(engine):
    print("\n⌨️ Terminal Input Active: Enter text prompts below anytime.")
    while True:
        try:
            manual_query = input("📝 ENTER TECHNICAL SCENARIO > ").strip()
            if manual_query:
                engine.process_query(manual_query, "[MANUAL INPUT]", "MANUAL_BAR")
        except (KeyboardInterrupt, EOFError):
            print("\nShutting down automation stream interface cleanly.")
            break

if __name__ == "__main__":
    os.system('cls' if os.name == 'nt' else 'clear')
    print("=" * 65)
    print("🌟 MINNURAJ SYSTEMS AUTOMATION CONSOLE ENGINE v6.5")
    print("   [🔒 PURE-SOFTWARE OS HARDWARE API INTERACTION ACTIVE]")
    print("=" * 65)
    
    engine = InterviewEngine()
    
    hotkey_thread = threading.Thread(target=windows_native_hotkey_listener, args=(engine,), daemon=True)
    hotkey_thread.start()
    
    threading.Thread(target=engine.start_audio_transcription_loop, daemon=True).start()
    
    handle_manual_input_loop(engine)