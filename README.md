# test-your-vocal-translation-skills
# 🚀 TranslaTest – Local Setup Guide

TranslaTest is an AI-powered translation evaluation app. It generates random sentences, captures your speech using the Web Speech API, and evaluates your translation using a local LLM via Ollama.
It can be scaled to many other languages by adding languages labels to App.vue
You can change your model according to your needs.

---

## ✨ Features

* 🎲 Generates random sentences for translation practice
* 🎤 Uses Web Speech API for voice input
* 🤖 Evaluates translations using a local LLM (Ollama)
* ⚡ FastAPI backend + Vue.js (TypeScript) frontend
* 🔒 Runs fully locally (no external API required)

---

## 📦 Prerequisites

Make sure you have the following installed:

* Python (3.9+ recommended)
* Node.js & npm
* Ollama

---

## 🧠 1. Install and Run Ollama

1. Install Ollama on your machine.
2. Pull a model (example):

```bash
ollama pull translategemma:4b
```

3. Start Ollama:

```bash
ollama serve
```

---

## ⚙️ 2. Backend Setup (FastAPI)

1. Create the backend project:

```bash
mkdir backend
cd backend
python -m venv venv
source venv/bin/activate  # On Linux/macOS
```

2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Add the provided `main.py` to your project.

4. Run the backend:

```bash
uvicorn main:app --reload
```

The API will be available at:

```
http://localhost:8000
```

---

## 🌐 3. Frontend Setup (Vue.js + TypeScript)

1. Create the frontend:

```bash
npm create vue@latest
```

* Enable **TypeScript** when prompted.

2. Setup project:

```bash
cd frontend
npm install
```

3. Replace `App.vue` with the provided file.

4. Configure API URL:

```ts
const API_URL = "http://localhost:8000"
```

* If using ngrok or another port, update accordingly.

5. Run the frontend:

```bash
npm run dev
```

Frontend will run on:

```
http://localhost:5173
```

---

## 🔄 How It Works

1. The app generates a random sentence.
2. You speak your translation using your microphone.
3. The browser captures audio via the Web Speech API.
4. The transcription is sent to the FastAPI backend.
5. The backend sends:

   * Original sentence
   * Your spoken translation
     to the LLM (via Ollama).
6. The LLM:

   * Generates the correct translation
   * Compares it with your answer
   * Returns a decision (correct / incorrect)

---

## 🔗 API Configuration Notes

* Ensure the frontend points to the correct backend URL.
* If using ngrok, replace the API URL with your public endpoint.
* Make sure CORS is enabled in FastAPI.

---

## 🛠️ Troubleshooting

* **Microphone not working**

  * Ensure browser permissions are enabled
  * Use HTTPS or localhost (required for Web Speech API)

* **404 errors**

  * Check API URL in frontend

* **CORS issues**

  * Verify FastAPI CORS middleware

* **Ollama not responding**

  * Ensure it’s running on `localhost:11434`

* **Model not found**

  ```bash
  ollama pull <model-name>
  ```

---

## ▶️ Running the Full Stack

1. Start Ollama
2. Start FastAPI backend
3. Start Vue frontend

Then open:

```
http://localhost:5173
```

---

## 📌 Notes

* You can change the LLM model depending on performance/quality needs.
* Works best in modern browsers (Chrome recommended for speech recognition).
* For production, consider Docker and HTTPS setup.

---

## 🚀 Future Improvements

* Multi-language support
* Difficulty levels
* User progress tracking
* Better evaluation scoring (not just correct/incorrect)

---

