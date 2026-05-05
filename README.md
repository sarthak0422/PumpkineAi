# 🎃 PumpkinAI: Intelligent Voice & Text Assistant

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![PyQt6](https://img.shields.io/badge/PyQt6-GUI-41CD52?style=for-the-badge&logo=qt&logoColor=white)
![Gemini](https://img.shields.io/badge/Google_Gemini-AI-4285F4?style=for-the-badge&logo=google-gemini&logoColor=white)

**PumpkinAI** is a high-performance, voice-activated desktop assistant with a futuristic dark-themed UI. It combines **local system automation** with **cloud-based LLM intelligence**, letting you control your PC and interact with AI naturally via voice or text.

---

## ✨ Features

- 🎙️ **Hybrid Input**  
  Switch seamlessly between voice commands and text input.

- 🧠 **Gemini Integration**  
  Powered by Google's `gemma-3n-e2b-it` model for advanced reasoning and contextual responses.

- 💻 **System Automation**  
  Open apps like VS Code, Spotify, Discord, or launch websites using natural language.

- 📂 **Studio AI Mode**  
  Trigger with *"using your knowledge..."* to automatically log detailed AI outputs into categorized files inside `studioaiprompt/`.

- 📱 **Responsive UI**  
  Custom PyQt6 interface optimized for laptops and high-DPI screens.

- 🔊 **Threaded Text-to-Speech**  
  Non-blocking TTS ensures smooth UI performance while responses are spoken.

---

## 🛠️ Tech Stack

- **Framework:** PyQt6 (GUI + Styling + Threading)  
- **AI Engine:** Google Generative AI (Gemini)  
- **Speech-to-Text:** SpeechRecognition (Google Web API)  
- **Text-to-Speech:** pyttsx3 (Offline)  
- **Concurrency:** Python Threading & Queue Management  

---

## 🚀 Getting Started

### 1. Prerequisites

- Python **3.10+**
- Internet connection (for Gemini + Speech Recognition)

---

### 2. Installation

Clone the repository and install dependencies:

```bash
git clone https://github.com/your-username/PumpkinAI.git
cd PumpkinAI
pip install PyQt6 speechrecognition pyttsx3 google-genai
```

### 3. API Configuration

Create a `config.py` file in the root directory:

```python
# config.py
API_KEY = "YOUR_GOOGLE_GENAI_API_KEY"
```
### 4. Run the Application
```python
python gui.py
```
## 🖼️ Preview

![PumpkinAI UI](https://github.com/sarthak0422/portfolio/blob/4bc1fbb4f998806dc9d057c860462067688b3acd/public/assets/pumpkinai.png)
