import { Conversation } from "@elevenlabs/client";

const ROLE_LABELS = {
  bank: "Bank Administrator",
  admin: "OCA1 Administrator",
  teamleader: "Team Leader",
  tracer: "Tracer",
  edc: "EDC",
};
let currentRole = "edc";
let voiceOn = true;
let activeConversation = null; // VoiceConversation or TextConversation from @elevenlabs/client

const roleRow = document.getElementById("roleRow");
const micBtn = document.getElementById("micBtn");
const micStatus = document.getElementById("micStatus");
const muteToggle = document.getElementById("muteToggle");
const clearBtn = document.getElementById("clearBtn");
const textInput = document.getElementById("textInput");
const textSend = document.getElementById("textSend");
const transcript = document.getElementById("transcript");
const micWarn = document.getElementById("micWarn");

/* ---------------- Role selector ---------------- */
function renderRoles() {
  roleRow.innerHTML = "";
  Object.keys(ROLE_LABELS).forEach((key) => {
    const btn = document.createElement("button");
    btn.className = "role-btn" + (key === currentRole ? " active" : "");
    btn.textContent = ROLE_LABELS[key];
    btn.disabled = !!activeConversation;
    btn.onclick = () => {
      currentRole = key;
      renderRoles();
    };
    roleRow.appendChild(btn);
  });
}
renderRoles();

/* ---------------- Transcript rendering ---------------- */
function addMessage(role, text, roleTag) {
  const empty = document.getElementById("emptyState");
  if (empty) empty.remove();
  const div = document.createElement("div");
  div.className = "msg " + role;
  if (role === "assistant" && roleTag) {
    const tag = document.createElement("span");
    tag.className = "role-tag";
    tag.textContent = "Answering as: " + roleTag;
    div.appendChild(tag);
  }
  const body = document.createElement("span");
  body.textContent = text;
  div.appendChild(body);
  transcript.appendChild(div);
  window.scrollTo(0, document.body.scrollHeight);
  return div;
}

/* ---------------- ElevenLabs Conversational AI session ---------------- */
async function getSignedUrl() {
  const res = await fetch("/api/get-signed-url");
  if (!res.ok) {
    throw new Error("Could not reach the assistant service (status " + res.status + ")");
  }
  const data = await res.json();
  if (!data.signedUrl) {
    throw new Error("Assistant service did not return a signed URL");
  }
  return data.signedUrl;
}

function setMicState(cls, statusText) {
  micBtn.classList.remove("listening", "thinking", "speaking");
  if (cls) micBtn.classList.add(cls);
  micStatus.textContent = statusText;
}

async function startSession({ textOnly }) {
  setMicState("thinking", "Connecting...");
  const signedUrl = await getSignedUrl();
  const conversation = await Conversation.startSession({
    signedUrl,
    textOnly,
    dynamicVariables: { role: currentRole },
    onConnect: () => {
      conversation.setVolume({ volume: voiceOn ? 1 : 0 });
      setMicState(textOnly ? null : "listening", textOnly ? "Connected (text mode)" : "Listening...");
      renderRoles();
    },
    onDisconnect: () => {
      activeConversation = null;
      setMicState(null, "Tap to start talking");
      renderRoles();
    },
    onModeChange: ({ mode }) => {
      if (textOnly) return;
      setMicState(mode === "speaking" ? "speaking" : "listening", mode === "speaking" ? "Speaking..." : "Listening...");
    },
    onMessage: ({ source, message }) => {
      if (source === "user") {
        addMessage("user", message);
      } else {
        addMessage("assistant", message, ROLE_LABELS[currentRole]);
      }
    },
    onError: (message) => {
      addMessage("error", "Assistant error: " + message);
    },
  });
  activeConversation = conversation;
  renderRoles();
  return conversation;
}

/* ---------------- Mic button ---------------- */
micBtn.onclick = async () => {
  if (activeConversation) {
    await activeConversation.endSession();
    return;
  }
  try {
    await startSession({ textOnly: false });
  } catch (err) {
    setMicState(null, "Tap to start talking");
    addMessage("error", "Couldn't start the assistant: " + err.message);
    console.error(err);
  }
};

/* ---------------- Mute toggle ---------------- */
muteToggle.onclick = () => {
  voiceOn = !voiceOn;
  muteToggle.textContent = voiceOn ? "\u{1F50A} Voice replies: ON" : "\u{1F507} Voice replies: OFF";
  if (activeConversation) {
    activeConversation.setVolume({ volume: voiceOn ? 1 : 0 });
  }
};

/* ---------------- Clear conversation ---------------- */
clearBtn.onclick = async () => {
  if (activeConversation) {
    await activeConversation.endSession();
  }
  transcript.innerHTML =
    '<div class="empty-state" id="emptyState"><b>Ask me anything about PlateIQ</b>Pick your role above, then tap the mic or type a question.</div>';
};

/* ---------------- Text fallback ----------------
   Typed questions start (or reuse) a session and send a text message.
   NOTE: if no voice session is active yet, this opens a text-only
   session — ElevenLabs' SDK does not speak replies in text-only mode,
   so a typed first question gets a typed-only reply. Tap the mic first
   if you want spoken replies to typed follow-ups too. */
textSend.onclick = async () => {
  const val = textInput.value.trim();
  if (!val) return;
  textInput.value = "";
  try {
    if (!activeConversation) {
      await startSession({ textOnly: true });
    }
    activeConversation.sendUserMessage(val);
  } catch (err) {
    addMessage("error", "Couldn't reach the assistant: " + err.message);
    console.error(err);
  }
};
textInput.addEventListener("keydown", (e) => {
  if (e.key === "Enter") textSend.click();
});

/* ---------------- Mic support check ---------------- */
if (!navigator.mediaDevices || !window.isSecureContext) {
  micWarn.style.display = "block";
  micBtn.disabled = true;
}
