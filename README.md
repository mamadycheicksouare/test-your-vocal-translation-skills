# test-your-vocal-translation-skills
# 🚀 TranslaTest

TranslaTest is an AI-powered translation evaluation app. It generates random sentences, captures your speech using the Web Speech API, and evaluates your translation.

## 📌 Live Test

🔗 Try the app here: [https://your-app.azurestaticapps.net](https://happy-tree-028a30c10.7.azurestaticapps.net/)

## ✨ Features

* 🎲 Generates random sentences for translation practice
* 🎤 Uses Web Speech API for voice input
* 🤖 Evaluates translations using a local LLM (Ollama)
- ⚡ FastAPI backend (Azure App Service) + Vue.js frontend (Azure Static Web Apps)  
- ☁️ Fully cloud-deployed (no local LLM required)  

---





## 🔄 How It Works

1. The app generates a random sentence.
2. You speak your translation using your microphone.
3. The browser captures audio via the Web Speech API.
4. The transcription is sent to the FastAPI backend.
5. The backend sends:

   * Original sentence
   * Your spoken translation
     to the LLM (via Gemini).
6. The LLM:

   * Generates the correct translation
   * Compares it with your answer
   * Returns a decision (correct / incorrect)

---




---

## 🚀 Future Improvements

* Multi-language support
* Difficulty levels
* User progress tracking
* Better evaluation scoring (not just correct/incorrect)

---

<img width="499" height="723" alt="1" src="https://github.com/user-attachments/assets/d6c5c662-5ef2-4843-a7f8-7b3a5ef57a2d" />

<br>

<img width="486" height="720" alt="4" src="https://github.com/user-attachments/assets/1847a04c-2529-4d6b-b4ab-db0645683546" />

<br>

<img width="486" height="720" alt="5" src="https://github.com/user-attachments/assets/d1e03bb5-13aa-4657-9a51-e203c57defb6" />


<br>


<img width="486" height="720" alt="6" src="https://github.com/user-attachments/assets/1a9b4948-6e11-4693-9e3d-46ef21545b83" />

<br>

<img width="496" height="720" alt="7" src="https://github.com/user-attachments/assets/98c984fc-df5b-46f1-9bc2-f794745a9699" />






