/**
 * AI Literacy Tutor — Frontend Application
 * Handles phase selection, chat with streaming SSE, image upload, and TTS.
 */

// ─── State ───────────────────────────────────────────────────────────────────
const state = {
  phases: [],
  currentPhase: null,
  sessionId: generateSessionId(),
  ttsEnabled: false,
  pendingImage: null,   // { file, dataUrl }
  isStreaming: false,
  modalContent: "",
};

// ─── DOM refs ─────────────────────────────────────────────────────────────────
const $ = (id) => document.getElementById(id);
const welcomeScreen   = $("welcome-screen");
const chatInterface   = $("chat-interface");
const phaseList       = $("phase-list");
const phaseCards      = $("phase-cards");
const phaseBadge      = $("phase-badge");
const phaseDetail     = $("phase-detail");
const messagesEl      = $("messages");
const messageInput    = $("message-input");
const sendBtn         = $("send-btn");
const imageInput      = $("image-input");
const imagePreviewArea = $("image-preview-area");
const imagePreview    = $("image-preview");
const removeImageBtn  = $("remove-image");
const ttsBtn          = $("tts-btn");
const clearChatBtn    = $("clear-chat-btn");
const changePhaseBtnEl = $("change-phase-btn");
const toolbarTitle    = $("toolbar-title");
const activityModal   = $("activity-modal");
const modalTitle      = $("modal-title");
const modalBody       = $("modal-body");
const modalClose      = $("modal-close");
const modalSendToChat = $("modal-send-to-chat");

// ─── Init ─────────────────────────────────────────────────────────────────────
async function init() {
  await loadPhases();
  bindEvents();
}

// ─── API Helpers ──────────────────────────────────────────────────────────────
async function loadPhases() {
  try {
    const res = await fetch("/api/phases");
    const data = await res.json();
    state.phases = data.phases;
    renderPhaseSidebar();
    renderPhaseCards();
  } catch (e) {
    console.error("Failed to load phases:", e);
  }
}

async function startSession(phaseId) {
  const fd = new FormData();
  fd.append("phase_id", phaseId);
  fd.append("session_id", state.sessionId);
  const res = await fetch("/api/session/start", { method: "POST", body: fd });
  return res.json();
}

async function clearSession() {
  await fetch(`/api/session/${state.sessionId}`, { method: "DELETE" });
  state.sessionId = generateSessionId();
}

// ─── Phase Selection ──────────────────────────────────────────────────────────
async function selectPhase(phaseId) {
  const phase = state.phases.find((p) => p.id === phaseId);
  if (!phase) return;

  // Reset session
  await clearSession();
  state.currentPhase = phase;

  // UI: switch to chat
  welcomeScreen.style.display = "none";
  chatInterface.style.display = "flex";
  chatInterface.style.flexDirection = "column";

  // Update header/toolbar
  phaseBadge.textContent = `Phase ${phase.id}: ${phase.name}`;
  toolbarTitle.textContent = `${phase.name} · ${phase.age_range}`;

  // Sidebar active state
  document.querySelectorAll(".phase-item").forEach((el) => {
    el.classList.toggle("active", parseInt(el.dataset.phaseId) === phaseId);
  });

  // Show phase detail
  renderPhaseDetail(phaseId);

  // Clear messages
  messagesEl.innerHTML = "";

  // Start session & show welcome
  const session = await startSession(phaseId);
  appendMessage("assistant", session.welcome_message);

  messageInput.focus();
}

function renderPhaseSidebar() {
  phaseList.innerHTML = state.phases
    .map(
      (p) => `
    <div class="phase-item" data-phase-id="${p.id}" onclick="selectPhase(${p.id})">
      <div class="phase-item-header">
        <span class="phase-number">${p.id}</span>
        <div>
          <div class="phase-item-title">${p.name}</div>
          <div class="phase-item-age">${p.age_range}</div>
        </div>
      </div>
    </div>`
    )
    .join("");
}

function renderPhaseCards() {
  phaseCards.innerHTML = state.phases
    .map(
      (p) => `
    <div class="phase-card" onclick="selectPhase(${p.id})">
      <div class="phase-card-num">${p.id}</div>
      <h3>${p.name}</h3>
      <div class="age">${p.age_range}</div>
      <p>${p.description}</p>
    </div>`
    )
    .join("");
}

async function renderPhaseDetail(phaseId) {
  try {
    const res = await fetch(`/api/phases/${phaseId}`);
    const phase = await res.json();

    $("detail-name").textContent = phase.name;
    $("detail-age").textContent = phase.age_range;
    $("detail-desc").textContent = phase.description;

    // Focus areas
    $("detail-focus").innerHTML = phase.focus_areas
      .map((f) => `<li>${f}</li>`)
      .join("");

    // Sight words
    if (phase.sight_words && phase.sight_words.length > 0) {
      $("sight-words-section").style.display = "block";
      $("detail-sightwords").innerHTML = phase.sight_words
        .slice(0, 30)
        .map(
          (w) =>
            `<span class="sight-word" onclick="practiceWord('${w}')">${w}</span>`
        )
        .join("");
    } else {
      $("sight-words-section").style.display = "none";
    }

    // Activity buttons
    $("activity-buttons").innerHTML = phase.activities
      .map(
        (a) =>
          `<button class="activity-btn" onclick="openActivityModal('${a.name}')">▶ ${a.name}</button>`
      )
      .join("");

    phaseDetail.style.display = "block";
  } catch (e) {
    console.error("Failed to load phase detail:", e);
  }
}

// ─── Chat ─────────────────────────────────────────────────────────────────────
async function sendMessage() {
  if (state.isStreaming) return;
  if (!state.currentPhase) return;

  const text = messageInput.value.trim();
  const imageData = state.pendingImage;

  if (!text && !imageData) return;

  // Disable input
  state.isStreaming = true;
  sendBtn.disabled = true;
  messageInput.disabled = true;

  // Show user message
  appendUserMessage(text, imageData?.dataUrl);

  // Clear input
  messageInput.value = "";
  autoResizeTextarea();
  clearImagePreview();

  // Show typing indicator
  const typingId = appendTyping();

  // Build FormData
  const fd = new FormData();
  fd.append("session_id", state.sessionId);
  fd.append("phase_id", state.currentPhase.id);
  fd.append("message", text);
  if (imageData?.file) {
    fd.append("image", imageData.file);
  }

  // Stream response
  let assistantBubble = null;
  let fullText = "";

  try {
    const res = await fetch("/api/chat", { method: "POST", body: fd });
    if (!res.ok) {
      throw new Error(`HTTP ${res.status}`);
    }

    removeTyping(typingId);
    assistantBubble = appendMessage("assistant", "");

    const reader = res.body.getReader();
    const decoder = new TextDecoder();
    let buffer = "";

    while (true) {
      const { done, value } = await reader.read();
      if (done) break;

      buffer += decoder.decode(value, { stream: true });
      const lines = buffer.split("\n");
      buffer = lines.pop(); // keep incomplete line

      for (const line of lines) {
        if (!line.startsWith("data: ")) continue;
        try {
          const evt = JSON.parse(line.slice(6));
          if (evt.type === "text") {
            fullText += evt.content;
            updateBubble(assistantBubble, fullText);
            scrollToBottom();
          } else if (evt.type === "done") {
            // Speak if TTS enabled
            if (state.ttsEnabled && fullText) {
              speak(fullText);
            }
          } else if (evt.type === "error") {
            updateBubble(assistantBubble, `❌ Error: ${evt.content}`);
          }
        } catch (_) { /* ignore parse errors */ }
      }
    }
  } catch (e) {
    removeTyping(typingId);
    if (!assistantBubble) assistantBubble = appendMessage("assistant", "");
    updateBubble(assistantBubble, `❌ Connection error: ${e.message}`);
  } finally {
    state.isStreaming = false;
    sendBtn.disabled = false;
    messageInput.disabled = false;
    messageInput.focus();
  }
}

// ─── Message Rendering ────────────────────────────────────────────────────────
function appendMessage(role, text) {
  const div = document.createElement("div");
  div.className = `message ${role}`;

  const avatar = document.createElement("div");
  avatar.className = "avatar";
  avatar.textContent = role === "assistant" ? "🤖" : "👤";

  const bubble = document.createElement("div");
  bubble.className = "bubble";
  if (text) bubble.innerHTML = markdownToHtml(text);

  div.appendChild(avatar);
  div.appendChild(bubble);
  messagesEl.appendChild(div);
  scrollToBottom();
  return bubble;
}

function appendUserMessage(text, imageDataUrl) {
  const div = document.createElement("div");
  div.className = "message user";

  const avatar = document.createElement("div");
  avatar.className = "avatar";
  avatar.textContent = "👤";

  const bubble = document.createElement("div");
  bubble.className = "bubble";

  if (imageDataUrl) {
    const img = document.createElement("img");
    img.src = imageDataUrl;
    img.alt = "Uploaded image";
    bubble.appendChild(img);
  }
  if (text) {
    const p = document.createElement("p");
    p.textContent = text;
    bubble.appendChild(p);
  }

  div.appendChild(avatar);
  div.appendChild(bubble);
  messagesEl.appendChild(div);
  scrollToBottom();
}

function updateBubble(bubble, text) {
  bubble.innerHTML = markdownToHtml(text);
}

function appendTyping() {
  const id = "typing-" + Date.now();
  const div = document.createElement("div");
  div.className = "message assistant";
  div.id = id;

  const avatar = document.createElement("div");
  avatar.className = "avatar";
  avatar.textContent = "🤖";

  const bubble = document.createElement("div");
  bubble.className = "bubble";
  bubble.innerHTML = `<div class="typing-indicator">
    <span class="typing-dot"></span>
    <span class="typing-dot"></span>
    <span class="typing-dot"></span>
  </div>`;

  div.appendChild(avatar);
  div.appendChild(bubble);
  messagesEl.appendChild(div);
  scrollToBottom();
  return id;
}

function removeTyping(id) {
  const el = $(id);
  if (el) el.remove();
}

function scrollToBottom() {
  messagesEl.scrollTop = messagesEl.scrollHeight;
}

// ─── Markdown Renderer (lightweight) ─────────────────────────────────────────
function markdownToHtml(text) {
  // Escape HTML first
  let html = text
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;");

  // Bold **text**
  html = html.replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>");
  // Italic *text*
  html = html.replace(/\*(.+?)\*/g, "<em>$1</em>");
  // Inline code `code`
  html = html.replace(/`([^`]+)`/g, "<code>$1</code>");
  // Headers
  html = html.replace(/^### (.+)$/gm, "<h3>$1</h3>");
  html = html.replace(/^## (.+)$/gm, "<h2>$1</h2>");
  html = html.replace(/^# (.+)$/gm, "<h1>$1</h1>");

  // Lists
  html = html.replace(/(^- .+(\n- .+)*)/gm, (match) => {
    const items = match
      .split("\n")
      .map((l) => `<li>${l.slice(2)}</li>`)
      .join("");
    return `<ul>${items}</ul>`;
  });
  html = html.replace(/(^\d+\. .+(\n\d+\. .+)*)/gm, (match) => {
    const items = match
      .split("\n")
      .map((l) => `<li>${l.replace(/^\d+\. /, "")}</li>`)
      .join("");
    return `<ol>${items}</ol>`;
  });

  // Paragraphs — split on double newlines
  const paragraphs = html.split(/\n{2,}/);
  html = paragraphs
    .map((p) => {
      p = p.trim();
      if (!p) return "";
      if (p.startsWith("<h") || p.startsWith("<ul") || p.startsWith("<ol"))
        return p;
      // Replace single newlines with <br>
      return `<p>${p.replace(/\n/g, "<br>")}</p>`;
    })
    .filter(Boolean)
    .join("");

  return html;
}

// ─── Image Upload ─────────────────────────────────────────────────────────────
function handleImageSelect(file) {
  if (!file) return;
  const reader = new FileReader();
  reader.onload = (e) => {
    state.pendingImage = { file, dataUrl: e.target.result };
    imagePreview.src = e.target.result;
    imagePreviewArea.style.display = "inline-flex";
  };
  reader.readAsDataURL(file);
}

function clearImagePreview() {
  state.pendingImage = null;
  imagePreview.src = "";
  imagePreviewArea.style.display = "none";
  imageInput.value = "";
}

// ─── Text-to-Speech ───────────────────────────────────────────────────────────
function speak(text) {
  if (!window.speechSynthesis) return;
  window.speechSynthesis.cancel();

  // Strip markdown/html for TTS
  const plain = text
    .replace(/<[^>]+>/g, "")
    .replace(/[*#`]/g, "")
    .replace(/\n+/g, " ")
    .trim();

  if (!plain) return;

  const utterance = new SpeechSynthesisUtterance(plain);
  utterance.rate = 0.9;
  utterance.pitch = 1.1;

  // Prefer a friendly, clear voice
  const voices = window.speechSynthesis.getVoices();
  const preferred = voices.find(
    (v) =>
      v.lang.startsWith("en") &&
      (v.name.includes("Samantha") || v.name.includes("Karen") || v.name.includes("Google") || v.name.includes("Natural"))
  );
  if (preferred) utterance.voice = preferred;

  window.speechSynthesis.speak(utterance);
}

function toggleTTS() {
  state.ttsEnabled = !state.ttsEnabled;
  ttsBtn.classList.toggle("active", state.ttsEnabled);
  ttsBtn.title = state.ttsEnabled ? "Text-to-speech ON" : "Text-to-speech OFF";
  if (!state.ttsEnabled) window.speechSynthesis?.cancel();
}

// ─── Sight Word Practice ──────────────────────────────────────────────────────
function practiceWord(word) {
  messageInput.value = `Let's practice the sight word: "${word}"`;
  messageInput.focus();
}

// ─── Activity Modal ───────────────────────────────────────────────────────────
async function openActivityModal(activityName) {
  if (!state.currentPhase) return;

  modalTitle.textContent = activityName;
  modalBody.innerHTML = '<div class="spinner"></div>';
  activityModal.style.display = "flex";
  state.modalContent = "";

  const fd = new FormData();
  fd.append("phase_id", state.currentPhase.id);
  fd.append("activity_type", activityName);
  fd.append("session_id", state.sessionId);

  try {
    const res = await fetch("/api/activity/generate", { method: "POST", body: fd });
    if (!res.ok) throw new Error("Failed");

    modalBody.innerHTML = "";
    const reader = res.body.getReader();
    const decoder = new TextDecoder();
    let buffer = "";
    let fullText = "";

    while (true) {
      const { done, value } = await reader.read();
      if (done) break;

      buffer += decoder.decode(value, { stream: true });
      const lines = buffer.split("\n");
      buffer = lines.pop();

      for (const line of lines) {
        if (!line.startsWith("data: ")) continue;
        try {
          const evt = JSON.parse(line.slice(6));
          if (evt.type === "text") {
            fullText += evt.content;
            modalBody.innerHTML = markdownToHtml(fullText);
            state.modalContent = fullText;
          }
        } catch (_) {}
      }
    }
  } catch (e) {
    modalBody.innerHTML = `<p>❌ Failed to generate activity: ${e.message}</p>`;
  }
}

function closeModal() {
  activityModal.style.display = "none";
  state.modalContent = "";
}

function sendActivityToChat() {
  if (!state.modalContent) return;
  closeModal();
  const text = `Let's do this activity:\n\n${state.modalContent}`;
  messageInput.value = text;
  messageInput.focus();
}

// ─── Utilities ────────────────────────────────────────────────────────────────
function generateSessionId() {
  return "session-" + Math.random().toString(36).slice(2, 10) + "-" + Date.now();
}

function autoResizeTextarea() {
  messageInput.style.height = "auto";
  messageInput.style.height = Math.min(messageInput.scrollHeight, 120) + "px";
}

// ─── Event Bindings ───────────────────────────────────────────────────────────
function bindEvents() {
  // Send on button click
  sendBtn.addEventListener("click", sendMessage);

  // Send on Enter (Shift+Enter = newline)
  messageInput.addEventListener("keydown", (e) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  });

  // Auto-resize textarea
  messageInput.addEventListener("input", autoResizeTextarea);

  // Image upload
  imageInput.addEventListener("change", (e) => {
    handleImageSelect(e.target.files[0]);
  });
  removeImageBtn.addEventListener("click", clearImagePreview);

  // Drag & drop image
  messagesEl.addEventListener("dragover", (e) => { e.preventDefault(); });
  messagesEl.addEventListener("drop", (e) => {
    e.preventDefault();
    const file = e.dataTransfer.files[0];
    if (file && file.type.startsWith("image/")) handleImageSelect(file);
  });

  // TTS
  ttsBtn.addEventListener("click", toggleTTS);

  // Clear chat
  clearChatBtn.addEventListener("click", async () => {
    if (!confirm("Clear the chat history and start over?")) return;
    await clearSession();
    state.sessionId = generateSessionId();
    messagesEl.innerHTML = "";
    if (state.currentPhase) {
      const session = await startSession(state.currentPhase.id);
      appendMessage("assistant", session.welcome_message);
    }
  });

  // Change phase
  changePhaseBtnEl.addEventListener("click", () => {
    welcomeScreen.style.display = "flex";
    chatInterface.style.display = "none";
    state.currentPhase = null;
    phaseBadge.textContent = "Choose a Phase";
    phaseDetail.style.display = "none";
    document.querySelectorAll(".phase-item").forEach((el) => el.classList.remove("active"));
  });

  // Modal
  modalClose.addEventListener("click", closeModal);
  modalSendToChat.addEventListener("click", sendActivityToChat);
  activityModal.addEventListener("click", (e) => {
    if (e.target === activityModal) closeModal();
  });

  // Load TTS voices (Chrome needs this event)
  window.speechSynthesis?.addEventListener("voiceschanged", () => {});

  // Paste image from clipboard
  document.addEventListener("paste", (e) => {
    const item = [...e.clipboardData.items].find((i) => i.type.startsWith("image/"));
    if (item) handleImageSelect(item.getAsFile());
  });
}

// ─── Start ────────────────────────────────────────────────────────────────────
init();
