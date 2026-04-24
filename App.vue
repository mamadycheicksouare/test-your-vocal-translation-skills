<template>
  <div
    class="min-h-screen flex flex-col items-center transition-colors duration-300 bg-white text-gray-900 dark:bg-gray-900 dark:text-white pt-8 gap-6"
  >
    <!-- Feedback Overlay -->
    <transition name="feedback-fade">
      <div
        v-if="feedbackState"
        class="fixed inset-0 z-50 pointer-events-none flex items-center justify-center"
      >
        <div
  class="absolute inset-0 transition-opacity duration-300"
  :class="feedbackState === 'correct' ? 'bg-green-500/20' : 'bg-red-500/20'"
></div>
        <div
          class="relative z-10 px-8 py-5 rounded-2xl shadow-2xl text-2xl font-bold tracking-wide flex flex-col items-center gap-2"
          :class="feedbackState === 'correct' ? 'bg-green-500 text-white' : 'bg-red-500 text-white'"
        >
          <span>{{ feedbackState === 'correct' ? sourceLangObj.correctLabel : sourceLangObj.incorrectLabel }}</span>
          <span v-if="feedbackState === 'incorrect' && aiTranslation" class="text-sm font-normal opacity-90 text-center max-w-xs">
            {{ aiTranslation }}
          </span>
        </div>
      </div>
    </transition>

    <div class="flex flex-col gap-2 self-start ml-3">
      <!-- LANGUAGES ROW -->
      <div class="flex items-center gap-3">
        <div class="relative">
          <select
            v-model="sourceLang"
            class="appearance-none px-2 py-2 pr-6 rounded-xl font-medium text-sm shadow-sm cursor-pointer bg-gray-100 dark:bg-gray-800 border border-gray-200 dark:border-gray-700 text-gray-800 dark:text-gray-100 hover:border-blue-400 dark:hover:border-blue-500 focus:outline-none focus:ring-2 focus:ring-blue-400 transition"
          >
            <option v-for="lang in availableSourceLangs" :key="lang.code" :value="lang.code">
              {{ lang.flag }} {{ lang.name }}
            </option>
          </select>
          <span class="pointer-events-none absolute right-2 top-1/2 -translate-y-1/2 text-gray-400 text-xs">▼</span>
        </div>

        <button
          @click="invertLanguages"
          class="w-9 h-9 flex items-center justify-center rounded-full shadow-md text-lg bg-blue-500 hover:bg-blue-600 active:scale-90 text-white transition-all duration-200"
          title="Swap languages"
        >
          ⇄
        </button>

        <div class="relative">
          <select
            v-model="targetLang"
            class="appearance-none px-2 py-2 pr-6 rounded-xl font-medium text-sm shadow-sm cursor-pointer bg-gray-100 dark:bg-gray-800 border border-gray-200 dark:border-gray-700 text-gray-800 dark:text-gray-100 hover:border-blue-400 dark:hover:border-blue-500 focus:outline-none focus:ring-2 focus:ring-blue-400 transition"
          >
            <option v-for="lang in availableTargetLangs" :key="lang.code" :value="lang.code">
              {{ lang.flag }} {{ lang.name }}
            </option>
          </select>
          <span class="pointer-events-none absolute right-2 top-1/2 -translate-y-1/2 text-gray-400 text-xs">▼</span>
        </div>
      </div>

      <!-- START BUTTON ROW -->
      <div class="flex items-center gap-3">
        <button
          @click="startSession"
          :disabled="isGenerating"
          class="flex items-center gap-2 px-4 py-2 rounded-xl font-semibold text-sm shadow-sm transition-all duration-200 active:scale-95 border"
          :class="isStarted
            ? 'bg-gray-100 dark:bg-gray-800 border-gray-200 dark:border-gray-700 text-gray-500 dark:text-gray-400 hover:border-blue-400'
            : 'bg-blue-500 hover:bg-blue-600 border-blue-500 text-white'"
        >
          <span v-if="isGenerating" class="animate-spin">⏳</span>
          <span v-else>{{ isStarted ? '🔄' : '▶' }}</span>
          {{ isStarted ? sourceLangObj.restartLabel : sourceLangObj.startLabel }}
        </button>

        <!-- Sentence counter -->
        <span
          v-if="isStarted && history.length > 0"
          class="text-xs font-medium text-gray-500 dark:text-gray-400 whitespace-nowrap"
        >
          {{ historyIndex + 1 }} / {{ history.length }}{{ isAtLatest ? '' : '' }}
        </span>
      </div>
    </div>

    <button
      @click="toggleTheme"
      class="absolute top-8 right-2 px-4 py-2 rounded-lg shadow-md bg-gray-200 dark:bg-gray-800 hover:scale-105 transition"
    >
      {{ isDark ? '🌙' : '☀️' }}
    </button>

    <!-- Source sentence -->
    <div class="w-full px-4 flex flex-col gap-2">
      <label class="text-xs font-semibold uppercase tracking-widest text-gray-500 dark:text-gray-400">
        {{ sourceLangObj.currentLabel }}
      </label>
      <div class="relative">
        <textarea
          v-model="currentSentence"
          rows="3"
          readonly
          class="w-full h-20 rounded-2xl px-4 py-3 resize-none bg-gray-100 dark:bg-gray-800 border border-gray-200 dark:border-gray-700 text-gray-800 dark:text-gray-100 text-base leading-relaxed focus:outline-none transition"
          :placeholder="!isStarted ? sourceLangObj.pressStartLabel : ''"
        ></textarea>
      </div>
    </div>

    <!-- User speech output -->
    <div class="w-full px-4 flex flex-col gap-2">
      <div
        class="w-full min-h-20 rounded-2xl px-4 py-3 relative bg-gray-100 dark:bg-gray-800 border border-gray-200 dark:border-gray-700 text-base leading-relaxed transition-all duration-200"
        :class="[
          isListening ? 'border-blue-400 dark:border-blue-500' : '',
          feedbackState === 'correct' ? 'border-green-400 dark:border-green-500 ring-2 ring-green-400/40' : '',
          feedbackState === 'incorrect' ? 'border-red-400 dark:border-red-500 ring-2 ring-red-400/40' : '',
        ]"
      >
        <span class="text-gray-800 dark:text-gray-100">{{ userTranslation }}</span>
        <span v-if="interimText" class="text-gray-400 dark:text-gray-500 italic">{{ interimText }}</span>

        <span
          v-if="!userTranslation && !interimText && !isListening"
          class="text-gray-400 dark:text-gray-600 text-sm"
        >
          {{ sourceLangObj.placeholderLabel }}
        </span>

        <button
          v-if="userTranslation"
          @click="userTranslation = ''"
          class="absolute top-2 right-3 text-gray-400 hover:text-gray-600 dark:hover:text-gray-300 text-xs font-medium transition"
        >
          ✕ {{ sourceLangObj.clearLabel }}
        </button>
      </div>

      <p v-if="sttNotSupported" class="text-xs text-red-400 mt-1 px-1">
        ⚠️ Speech recognition is not supported in this browser.
      </p>
    </div>

    <!-- Submit button -->
    <div class="w-full px-4">
      <button
        @click="submitTranslation"
        :disabled="!currentSentence || !userTranslation || isSubmitting"
        class="w-full py-3 rounded-2xl font-semibold text-sm shadow-md transition-all duration-200 active:scale-95 flex items-center justify-center gap-2"
        :class="
          !currentSentence || !userTranslation || isSubmitting
            ? 'bg-gray-200 dark:bg-gray-700 text-gray-400 dark:text-gray-500 cursor-not-allowed'
            : 'bg-blue-500 hover:bg-blue-600 text-white cursor-pointer'
        "
      >
        <span v-if="isSubmitting" class="animate-spin text-base">⏳</span>
        <span v-else>✉️</span>
        {{ isSubmitting ? sourceLangObj.checkingLabel : sourceLangObj.submitLabel }}
      </button>

      <p v-if="submitError" class="text-xs text-red-400 mt-2 px-1 text-center">
        ⚠️ {{ submitError }}
      </p>
      <p v-if="generateError" class="text-xs text-red-400 mt-2 px-1 text-center">
        ⚠️ {{ generateError }}
      </p>
    </div>

    <!-- Prev / Mic / Next -->
    <div class="flex items-center justify-center gap-6 mt-4 mb-2">
      <button
        @click="prevSentence"
        :disabled="!isStarted || historyIndex <= 0"
        class="px-4 py-2 rounded-xl text-sm font-medium shadow-sm transition-all duration-200 active:scale-95 bg-gray-100 dark:bg-gray-800 border border-gray-200 dark:border-gray-700 text-gray-700 dark:text-gray-300 hover:border-blue-400 dark:hover:border-blue-500 disabled:opacity-40 disabled:cursor-not-allowed"
      >
        {{ sourceLangObj.prevLabel }}
      </button>

      <div class="flex flex-col items-center justify-center">
        <div class="relative flex items-center justify-center" style="width: 120px; height: 120px">
          <div
            class="absolute rounded-full transition-all duration-75"
            :style="{
              width: ringSize + 'px',
              height: ringSize + 'px',
              backgroundColor: isListening ? 'rgba(59,130,246,0.15)' : 'transparent',
              border: isListening ? '2px solid rgba(59,130,246,0.4)' : 'none',
            }"
          />
          <button
            @click="toggleListening"
            :disabled="!currentSentence || !isStarted"
            class="relative z-10 w-16 h-16 rounded-full flex items-center justify-center shadow-lg transition-all duration-200 active:scale-95 focus:outline-none focus:ring-4 focus:ring-blue-300"
            :class="
              isListening
                ? 'bg-blue-500 hover:bg-blue-600'
                : !currentSentence || !isStarted
                  ? 'bg-gray-100 dark:bg-gray-800 opacity-40 cursor-not-allowed'
                  : 'bg-gray-200 dark:bg-gray-700 hover:bg-gray-300 dark:hover:bg-gray-600'
            "
          >
            <svg
              xmlns="http://www.w3.org/2000/svg"
              class="w-7 h-7"
              :class="isListening ? 'text-white' : 'text-gray-600 dark:text-gray-300'"
              viewBox="0 0 24 24"
              fill="currentColor"
            >
              <path d="M12 1a4 4 0 0 1 4 4v6a4 4 0 0 1-8 0V5a4 4 0 0 1 4-4z" />
              <path d="M19 10a1 1 0 0 0-2 0 5 5 0 0 1-10 0 1 1 0 0 0-2 0 7 7 0 0 0 6 6.93V19H9a1 1 0 0 0 0 2h6a1 1 0 0 0 0-2h-2v-2.07A7 7 0 0 0 19 10z" />
            </svg>
          </button>
        </div>

        <p
          class="mt-2 text-xs font-medium tracking-wide transition-colors duration-200"
          :class="isListening ? 'text-blue-500' : 'text-gray-400 dark:text-gray-500'"
        >
          {{ isListening ? sourceLangObj.listeningLabel : sourceLangObj.tapLabel }}
        </p>
      </div>

      <button
        @click="nextSentence"
        :disabled="!isStarted || isGenerating"
        class="px-4 py-2 rounded-xl text-sm font-medium shadow-sm transition-all duration-200 active:scale-95 bg-gray-100 dark:bg-gray-800 border border-gray-200 dark:border-gray-700 text-gray-700 dark:text-gray-300 hover:border-blue-400 dark:hover:border-blue-500 disabled:opacity-40 disabled:cursor-not-allowed flex items-center gap-1"
      >
        <span v-if="isGenerating && isAtLatest" class="animate-spin text-xs">⏳</span>
        {{ sourceLangObj.nextLabel }}
      </button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted, watch } from 'vue'

// ── App State ─────────────────────────────────────────────
const isDark = ref<boolean>(true)
const currentSentence = ref<string>('')
const userTranslation = ref<string>('')
const interimText = ref<string>('')

// ── Session / History ─────────────────────────────────────
// Stores up to MAX_HISTORY past sentences (ring buffer via slice)
const MAX_HISTORY = 5
const isStarted = ref(false)
const isGenerating = ref(false)
const generateError = ref('')
const history = ref<string[]>([])   // ordered oldest→newest, max 5
const historyIndex = ref(-1)        // current position in history

const isAtLatest = computed(() => historyIndex.value === history.value.length - 1)

async function generateSentence(): Promise<string | null> {
  isGenerating.value = true
  generateError.value = ''
  try {
    const response = await fetch("https://flatterer-trapped-doorman.ngrok-free.dev/generate",  {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ source: sourceLangObj.value.name }),
    })
    if (!response.ok) {
      const err = await response.json().catch(() => ({}))
      throw new Error(err.detail || `Server error ${response.status}`)
    }
    const data = await response.json()
    return data.sentence ?? null
  } catch (e: any) {
    generateError.value = e.message ?? 'Unknown error'
    return null
  } finally {
    isGenerating.value = false
  }
}

async function startSession() {
  stopListening()
  clearFeedback()
  userTranslation.value = ''
  history.value = []
  historyIndex.value = -1
  isStarted.value = false

  const sentence = await generateSentence()
  if (!sentence) return

  history.value = [sentence]
  historyIndex.value = 0
  currentSentence.value = sentence
  isStarted.value = true
}

async function nextSentence() {
  if (!isStarted.value) return
  stopListening()
  clearFeedback()
  userTranslation.value = ''
  interimText.value = ''

  // If we're NOT at the latest, just move forward in history
  if (!isAtLatest.value) {
    historyIndex.value++
    currentSentence.value = history.value[historyIndex.value] ?? ''
    return
  }

  // At the latest → generate a new one
  const sentence = await generateSentence()
  if (!sentence) return

  // Keep max 5 in buffer
  if (history.value.length >= MAX_HISTORY) {
    history.value.shift()
    // historyIndex stays the same (now points one step back effectively)
  } else {
    historyIndex.value++
  }
  history.value.push(sentence)
  historyIndex.value = history.value.length - 1
  currentSentence.value = sentence
}

function prevSentence() {
  if (!isStarted.value || historyIndex.value <= 0) return
  stopListening()
  clearFeedback()
  userTranslation.value = ''
  interimText.value = ''

  historyIndex.value--
  currentSentence.value = history.value[historyIndex.value] ?? ''
}

// ── Feedback State ────────────────────────────────────────
const feedbackState = ref<'correct' | 'incorrect' | null>(null)
const aiTranslation = ref<string>('')
const isSubmitting = ref(false)
const submitError = ref<string>('')
let feedbackTimer: ReturnType<typeof setTimeout> | null = null

// ── Theme Logic ───────────────────────────────────────────
function toggleTheme() {
  isDark.value = !isDark.value
  applyTheme()
}

function applyTheme() {
  const root = document.documentElement
  if (isDark.value) {
    root.classList.add('dark')
    localStorage.setItem('theme', 'dark')
  } else {
    root.classList.remove('dark')
    localStorage.setItem('theme', 'light')
  }
}

onMounted(() => {
  const saved = localStorage.getItem('theme')
  if (saved === 'dark') {
    isDark.value = true
    document.documentElement.classList.add('dark')
  }
})

// ── Languages Config ──────────────────────────────────────
interface AppLanguage {
  code: string
  name: string
  flag: string
  bcp47: string
  startLabel: string
  restartLabel: string
  tapLabel: string
  listeningLabel: string
  currentLabel: string
  translationLabel: string
  placeholderLabel: string
  pressStartLabel: string
  clearLabel: string
  prevLabel: string
  nextLabel: string
  submitLabel: string
  checkingLabel: string
  correctLabel: string
  incorrectLabel: string
}

// 💡 This list can be scaled to any language — just add a new entry following the same shape.
const languages: AppLanguage[] = [
  {
    code: 'en',
    name: 'English',
    flag: '🇬🇧',
    bcp47: 'en-GB',
    startLabel: 'Start',
    restartLabel: 'Restart',
    tapLabel: 'Tap to speak',
    listeningLabel: 'Listening...',
    currentLabel: 'Current sentence',
    translationLabel: 'Your speech',
    placeholderLabel: 'Your spoken words will appear here...',
    pressStartLabel: 'Press Start to generate a sentence...',
    clearLabel: 'clear',
    prevLabel: 'Prev',
    nextLabel: 'Next',
    submitLabel: 'Check my translation',
    checkingLabel: 'Checking...',
    correctLabel: '✓ Correct!',
    incorrectLabel: '✗ Incorrect',
  },
  {
    code: 'fr',
    name: 'Français',
    flag: '🇫🇷',
    bcp47: 'fr-FR',
    startLabel: 'Commencer',
    restartLabel: 'Recommencer',
    tapLabel: 'Appuyer pour parler',
    listeningLabel: 'Écoute en cours...',
    currentLabel: 'Phrase actuelle',
    translationLabel: 'Votre discours',
    placeholderLabel: 'Vos mots apparaîtront ici...',
    pressStartLabel: 'Appuyez sur Commencer pour générer une phrase...',
    clearLabel: 'effacer',
    prevLabel: 'Précédent',
    nextLabel: 'Suivant',
    submitLabel: 'Vérifier ma traduction',
    checkingLabel: 'Vérification...',
    correctLabel: '✓ Correct !',
    incorrectLabel: '✗ Incorrect',
  },
    
  {
    code: 'de',
    name: 'Deutsch',
    flag: '🇩🇪',
    bcp47: 'de-DE',
    startLabel: 'Start',
    restartLabel: 'Neu starten',
    tapLabel: 'Zum Sprechen tippen',
    listeningLabel: 'Höre zu...',
    currentLabel: 'Aktueller Satz',
    translationLabel: 'Deine Sprache',
    placeholderLabel: 'Deine Wörter erscheinen hier...',
    pressStartLabel: 'Drücke Start, um einen Satz zu generieren...',
    clearLabel: 'löschen',
    prevLabel: 'Zurück',
    nextLabel: 'Weiter',
    submitLabel: 'Übersetzung prüfen',
    checkingLabel: 'Wird geprüft...',
    correctLabel: '✓ Richtig!',
    incorrectLabel: '✗ Falsch',
  },
  {
    code: 'es',
    name: 'Español',
    flag: '🇪🇸',
    bcp47: 'es-ES',
    startLabel: 'Iniciar',
    restartLabel: 'Reiniciar',
    tapLabel: 'Toca para hablar',
    listeningLabel: 'Escuchando...',
    currentLabel: 'Frase actual',
    translationLabel: 'Tu voz',
    placeholderLabel: 'Tus palabras aparecerán aquí...',
    pressStartLabel: 'Pulsa Iniciar para generar una frase...',
    clearLabel: 'borrar',
    prevLabel: 'Anterior',
    nextLabel: 'Siguiente',
    submitLabel: 'Verificar mi traducción',
    checkingLabel: 'Verificando...',
    correctLabel: '✓ ¡Correcto!',
    incorrectLabel: '✗ Incorrecto',
  },
  {
    code: 'it',
    name: 'Italiano',
    flag: '🇮🇹',
    bcp47: 'it-IT',
    startLabel: 'Inizia',
    restartLabel: 'Ricomincia',
    tapLabel: 'Tocca per parlare',
    listeningLabel: 'In ascolto...',
    currentLabel: 'Frase corrente',
    translationLabel: 'La tua voce',
    placeholderLabel: 'Le tue parole appariranno qui...',
    pressStartLabel: 'Premi Inizia per generare una frase...',
    clearLabel: 'cancella',
    prevLabel: 'Precedente',
    nextLabel: 'Successivo',
    submitLabel: 'Controlla la mia traduzione',
    checkingLabel: 'Controllo in corso...',
    correctLabel: '✓ Corretto!',
    incorrectLabel: '✗ Scorretto',
  },
  {
    code: 'ja',
    name: '日本語',
    flag: '🇯🇵',
    bcp47: 'ja-JP',
    startLabel: 'スタート',
    restartLabel: 'やり直す',
    tapLabel: 'タップして話す',
    listeningLabel: '聞いています...',
    currentLabel: '現在の文',
    translationLabel: 'あなたの音声',
    placeholderLabel: '話した言葉がここに表示されます...',
    pressStartLabel: 'スタートを押して文章を生成...',
    clearLabel: 'クリア',
    prevLabel: '前へ',
    nextLabel: '次へ',
    submitLabel: '翻訳を確認する',
    checkingLabel: '確認中...',
    correctLabel: '✓ 正解！',
    incorrectLabel: '✗ 不正解',
  },
  
]

const sourceLang = ref('en')
const targetLang = ref('fr')

const availableSourceLangs = computed(() =>
  languages.filter((l) => l.code !== targetLang.value)
)

const availableTargetLangs = computed(() =>
  languages.filter((l) => l.code !== sourceLang.value)
)

const sourceLangObj = computed(() =>
  languages.find((l) => l.code === sourceLang.value)!
)

const targetLangObj = computed(() =>
  languages.find((l) => l.code === targetLang.value)!
)

function invertLanguages() {
  const tmp = sourceLang.value
  sourceLang.value = targetLang.value
  targetLang.value = tmp

  stopListening()
  currentSentence.value = ''
  userTranslation.value = ''
  clearFeedback()
  isStarted.value = false
  history.value = []
  historyIndex.value = -1
}

// ── Submit Translation ────────────────────────────────────
async function submitTranslation() {
  if (!currentSentence.value || !userTranslation.value) return

  isSubmitting.value = true
  submitError.value = ''
  clearFeedback()
  stopListening()

  try {
const response = await fetch("https://flatterer-trapped-doorman.ngrok-free.dev/translate", {      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        text: currentSentence.value,
        user_translation: userTranslation.value,
        source: sourceLangObj.value.name,
        target: targetLangObj.value.name,
      }),
    })

    if (!response.ok) {
      const err = await response.json().catch(() => ({}))
      throw new Error(err.detail || `Server error ${response.status}`)
    }

    const data = await response.json()
    const decision: 'correct' | 'incorrect' =
      data.decision?.toLowerCase() === 'correct' ? 'correct' : 'incorrect'

    aiTranslation.value = data.translation ?? ''
    feedbackState.value = decision

    if (feedbackTimer) clearTimeout(feedbackTimer)
    feedbackTimer = setTimeout(() => {
      feedbackState.value = null
    }, 8000)

    if (decision === 'correct') {
      speakText(userTranslation.value, targetLangObj.value.bcp47)
    } else {
      speakText(data.translation, targetLangObj.value.bcp47)
    }
  } catch (e: any) {
    submitError.value = e.message ?? 'Unknown error'
  } finally {
    isSubmitting.value = false
  }
}

function clearFeedback() {
  feedbackState.value = null
  aiTranslation.value = ''
  submitError.value = ''
  if (feedbackTimer) {
    clearTimeout(feedbackTimer)
    feedbackTimer = null
  }
}

// ── Text-to-Speech ────────────────────────────────────────
function speakText(text: string, lang: string) {
  if (!text || !window.speechSynthesis) return

  window.speechSynthesis.cancel()

  const utterance = new SpeechSynthesisUtterance(text)
  utterance.lang = lang
  utterance.rate = 0.9
  utterance.pitch = 1

  const voices = window.speechSynthesis.getVoices()
  const match = voices.find((v) => v.lang.startsWith(lang.split('-')[0] ?? lang))
  if (match) utterance.voice = match

  window.speechSynthesis.speak(utterance)
}

// ── Speech Recognition ────────────────────────────────────
const sttNotSupported = ref(false)
let recognition: any = null

function buildRecognition() {
  const SpeechRecognition =
    (window as any).SpeechRecognition || (window as any).webkitSpeechRecognition

  if (!SpeechRecognition) {
    sttNotSupported.value = true
    return null
  }

  const r = new SpeechRecognition()
  r.continuous = true
  r.interimResults = true
  r.lang = targetLangObj.value.bcp47

  r.onresult = (event: any) => {
    let interim = ''
    let final = ''

    for (let i = event.resultIndex; i < event.results.length; i++) {
      const transcript = event.results[i][0].transcript
      if (event.results[i].isFinal) final += transcript
      else interim += transcript
    }

    if (final) {
      userTranslation.value += (userTranslation.value ? ' ' : '') + final.trim()
      interimText.value = ''
    } else {
      interimText.value = interim
    }
  }

  r.onerror = () => stopListening()
  r.onend = () => {
    if (isListening.value) r.start()
  }

  return r
}

// ── Microphone Control ────────────────────────────────────
const isListening = ref(false)
const ringSize = ref(80)
let stream: MediaStream | null = null
let ringInterval: ReturnType<typeof setInterval> | null = null

async function toggleListening() {
  if (!currentSentence.value) return
  if (isListening.value) stopListening()
  else await startListening()
}

async function startListening() {
  try {
    stream = await navigator.mediaDevices.getUserMedia({ audio: true })
    recognition = buildRecognition()
    recognition?.start()
    isListening.value = true

    ringSize.value = 80
    ringInterval = setInterval(() => {
      ringSize.value = 80 + Math.random() * 40
    }, 150)
  } catch {
    console.error('Mic access denied')
  }
}

function stopListening() {
  isListening.value = false
  interimText.value = ''
  recognition?.stop()
  recognition = null
  stream?.getTracks().forEach((t) => t.stop())
  stream = null

  if (ringInterval) {
    clearInterval(ringInterval)
    ringInterval = null
  }
  ringSize.value = 80
}

watch(currentSentence, (val) => {
  if (!val && isListening.value) stopListening()
})

watch([sourceLang, targetLang], () => {
  if (isListening.value) stopListening()
})

onUnmounted(() => {
  stopListening()
  clearFeedback()
  window.speechSynthesis?.cancel()
})
</script>

<style scoped>
.feedback-fade-enter-active,
.feedback-fade-leave-active {
  transition: opacity 0.3s ease, transform 0.3s ease;
}
.feedback-fade-enter-from,
.feedback-fade-leave-to {
  opacity: 0;
  transform: scale(0.9);
}
</style>