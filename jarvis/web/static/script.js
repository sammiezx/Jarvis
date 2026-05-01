/* JARVIS web portal — chat client.
 *
 * Streams from /api/chat (SSE), renders streaming assistant text,
 * tool-call cards, and tool results. Browser holds the conversation history.
 */

const messagesEl = document.getElementById('messages');
const inputEl = document.getElementById('input');
const formEl = document.getElementById('input-form');
const sendBtn = document.getElementById('send-btn');
const clearBtn = document.getElementById('clear-btn');
const micBtn = document.getElementById('mic-btn');
const speakerBtn = document.getElementById('speaker-btn');
const handsFreeBtn = document.getElementById('handsfree-btn');
const toolsListEl = document.getElementById('tools-list');
const clockEl = document.getElementById('clock');

let history = []; // [{role, content}, ...] — user/assistant text only
let busy = false;

// ── Clock ──────────────────────────────────────────────────────────
function pad(n) { return n.toString().padStart(2, '0'); }
function updateClock() {
    const d = new Date();
    clockEl.textContent = `${pad(d.getHours())}:${pad(d.getMinutes())}:${pad(d.getSeconds())}`;
}
updateClock();
setInterval(updateClock, 1000);

// ── Auto-resize textarea ───────────────────────────────────────────
inputEl.addEventListener('input', () => {
    inputEl.style.height = 'auto';
    inputEl.style.height = Math.min(inputEl.scrollHeight, 160) + 'px';
});

inputEl.addEventListener('keydown', (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
        e.preventDefault();
        formEl.dispatchEvent(new Event('submit'));
    }
});

// ── Tools list ─────────────────────────────────────────────────────
async function loadTools() {
    try {
        const r = await fetch('/api/tools');
        const data = await r.json();
        toolsListEl.innerHTML = '';
        for (const tool of data.tools) {
            const li = document.createElement('li');
            li.className = 'tool-item';
            li.dataset.name = tool.name;
            const name = document.createElement('span');
            name.className = 'tool-name';
            name.textContent = tool.name;
            const desc = document.createElement('span');
            desc.className = 'tool-desc';
            desc.textContent = tool.description;
            li.appendChild(name);
            li.appendChild(desc);
            toolsListEl.appendChild(li);
        }
    } catch (e) {
        toolsListEl.innerHTML = '<li style="color:var(--hud-red);padding:12px;">tools unreachable</li>';
    }
}

function flashTool(name) {
    const el = toolsListEl.querySelector(`[data-name="${name}"]`);
    if (!el) return;
    el.classList.add('active');
    setTimeout(() => el.classList.remove('active'), 2200);
}

// ── Message rendering ──────────────────────────────────────────────
function addMessage(role, content) {
    const div = document.createElement('div');
    div.className = `message ${role}`;
    div.textContent = content;
    messagesEl.appendChild(div);
    scrollToBottom();
    return div;
}

function addToolCallCard(name, args) {
    const card = document.createElement('div');
    card.className = 'tool-call';
    const argsStr = (typeof args === 'object' && Object.keys(args).length === 0)
        ? '(no arguments)'
        : JSON.stringify(args, null, 2);
    card.innerHTML = `
        <div class="tool-call-header">
            <span class="tool-call-icon"></span>
            <span class="tool-call-name">${escapeHtml(name)}</span>
            <span class="tool-call-tag">tool · running</span>
        </div>
        <div class="tool-call-section tool-call-args">
            <span class="label">arguments</span>
            ${escapeHtml(argsStr)}
        </div>
        <div class="tool-call-section tool-call-result">
            <span class="label">result</span>
            <em style="opacity:0.6">awaiting...</em>
        </div>
    `;
    messagesEl.appendChild(card);
    flashTool(name);
    scrollToBottom();
    return card;
}

function setToolResult(card, result, isError) {
    card.classList.add('done');
    const tag = card.querySelector('.tool-call-tag');
    if (tag) tag.textContent = isError ? 'tool · error' : 'tool · ok';
    const resultEl = card.querySelector('.tool-call-result');
    resultEl.innerHTML = '<span class="label">result</span>';
    const text = document.createTextNode(result);
    resultEl.appendChild(text);
    if (isError) resultEl.classList.add('error');
    scrollToBottom();
}

function scrollToBottom() {
    messagesEl.scrollTop = messagesEl.scrollHeight;
}

function escapeHtml(s) {
    return s.replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
}

// ── Send + stream ──────────────────────────────────────────────────
async function sendMessage(message) {
    if (!message || busy) return;
    busy = true;
    sendBtn.disabled = true;

    addMessage('user', message);
    history.push({ role: 'user', content: message });

    let assistantBubble = null;
    let assistantText = '';
    const cardsById = {};

    function ensureBubble() {
        if (!assistantBubble) {
            assistantBubble = addMessage('assistant', '');
            assistantBubble.classList.add('thinking');
        }
        return assistantBubble;
    }

    try {
        const response = await fetch('/api/chat', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ message, history: history.slice(0, -1) }),
        });

        if (!response.ok || !response.body) {
            throw new Error(`HTTP ${response.status}`);
        }

        const reader = response.body.getReader();
        const decoder = new TextDecoder();
        let buffer = '';

        while (true) {
            const { done, value } = await reader.read();
            if (done) break;
            buffer += decoder.decode(value, { stream: true });

            const events = buffer.split('\n\n');
            buffer = events.pop(); // possibly incomplete event back to buffer

            for (const evt of events) {
                if (!evt.startsWith('data: ')) continue;
                let payload;
                try { payload = JSON.parse(evt.substring(6)); }
                catch { continue; }

                if (payload.type === 'text') {
                    ensureBubble();
                    assistantText += payload.content;
                    assistantBubble.textContent = assistantText;
                    scrollToBottom();
                } else if (payload.type === 'tool_call') {
                    // Finalize any in-progress assistant bubble before showing the tool call
                    if (assistantBubble) {
                        assistantBubble.classList.remove('thinking');
                        if (!assistantText) assistantBubble.remove();
                        assistantBubble = null;
                        assistantText = '';
                    }
                    cardsById[payload.id] = addToolCallCard(payload.name, payload.args || {});
                } else if (payload.type === 'tool_result') {
                    const card = cardsById[payload.id];
                    if (card) setToolResult(card, payload.result, payload.error);
                } else if (payload.type === 'done') {
                    ensureBubble();
                    if (payload.content && !assistantText) {
                        assistantText = payload.content;
                        assistantBubble.textContent = assistantText;
                    }
                } else if (payload.type === 'error') {
                    ensureBubble();
                    assistantBubble.classList.add('error');
                    assistantBubble.textContent = `[error] ${payload.message}`;
                }
            }
        }
    } catch (e) {
        ensureBubble();
        assistantBubble.classList.add('error');
        assistantBubble.textContent = `[connection error] ${e.message}`;
    } finally {
        if (assistantBubble) assistantBubble.classList.remove('thinking');
        if (assistantText.trim()) {
            history.push({ role: 'assistant', content: assistantText });
        }
        busy = false;
        sendBtn.disabled = false;
        inputEl.focus();
    }
}

formEl.addEventListener('submit', (e) => {
    e.preventDefault();
    const msg = inputEl.value.trim();
    if (!msg) return;
    inputEl.value = '';
    inputEl.style.height = 'auto';
    sendMessage(msg);
});

clearBtn.addEventListener('click', () => {
    if (busy) return;
    history = [];
    messagesEl.innerHTML = '';
    bootSequence();
});

// ── Boot sequence ──────────────────────────────────────────────────
function bootSequence() {
    const lines = [
        'Initialising research agent...',
        'Loading tactical suite...',
        'Establishing link to language model...',
        'All systems online. How may I assist with your research today, sir?',
    ];
    let i = 0;
    function next() {
        if (i >= lines.length) return;
        const isFinal = i === lines.length - 1;
        const div = addMessage('assistant', lines[i]);
        if (!isFinal) div.style.opacity = '0.65';
        i++;
        setTimeout(next, isFinal ? 0 : 350);
    }
    next();
}

loadTools();
bootSequence();

/* ── Browser-based voice (Web Speech API) ──────────────────────────── *
 * Both run in the browser via cloud services (no CPU cost on this box).
 * STT: SpeechRecognition  (Chrome/Edge — uses Google's STT)
 * TTS: SpeechSynthesis    (built-in OS voices)
 */

// --- STT: tap-to-talk via browser SpeechRecognition ---
const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
let recognition = null;
let listening = false;

if (SpeechRecognition) {
    recognition = new SpeechRecognition();
    recognition.lang = 'en-US';
    recognition.interimResults = true;
    recognition.continuous = false;
    recognition.maxAlternatives = 1;

    recognition.onresult = (event) => {
        let final = '';
        let interim = '';
        for (let i = event.resultIndex; i < event.results.length; i++) {
            const t = event.results[i][0].transcript;
            if (event.results[i].isFinal) final += t;
            else interim += t;
        }
        // Show live transcription in the input box
        inputEl.value = (final + interim).trim();
        inputEl.style.height = 'auto';
        inputEl.style.height = Math.min(inputEl.scrollHeight, 160) + 'px';
    };

    recognition.onend = () => {
        listening = false;
        micBtn.classList.remove('listening');
        const text = inputEl.value.trim();

        // Drop empty / very short / echo-of-Jarvis transcripts.  Without these
        // guards, hands-free mode loops on its own TTS bleed through the mic.
        const tooShort = text.length < 4;
        const isEcho = !tooShort && transcriptIsEcho(text);
        const drop = !text || tooShort || isEcho;

        if (drop) {
            if (handsFree) {
                consecutiveEmptyCaptures++;
                if (consecutiveEmptyCaptures >= MAX_EMPTY_LOOPS) {
                    // Probably an echo/feedback loop the guards can't fully break.
                    // Bail out of hands-free instead of looping forever.
                    handsFree = false;
                    handsFreeBtn.dataset.on = 'false';
                    handsFreeBtn.title = 'Hands-free conversation — auto-listen, speak, repeat';
                    consecutiveEmptyCaptures = 0;
                    addMessage('assistant', '[hands-free paused — kept hearing only echo. use headphones for cleanest results.]');
                    return;
                }
                scheduleHandsFreeListen();
            }
            return;
        }

        consecutiveEmptyCaptures = 0;
        inputEl.value = '';
        inputEl.style.height = 'auto';
        sendMessage(text);
    };

    recognition.onerror = (e) => {
        listening = false;
        micBtn.classList.remove('listening');
        console.warn('STT error:', e.error);
    };

    micBtn.addEventListener('click', () => {
        if (busy) return;
        if (listening) {
            recognition.stop();
            return;
        }
        try {
            inputEl.value = '';
            recognition.start();
            listening = true;
            micBtn.classList.add('listening');
        } catch (e) {
            console.warn('STT start failed:', e);
        }
    });
} else {
    micBtn.disabled = true;
    micBtn.title = 'Browser does not support speech recognition (use Chrome or Edge)';
}

// --- TTS: speak assistant responses when toggle is on ---
let speakOn = false;
let voicesLoaded = false;
let preferredVoice = null;

function pickVoice() {
    const voices = speechSynthesis.getVoices();
    if (!voices.length) return null;
    // Prefer male / "deep" English voices that sound vaguely Jarvis-like
    const wanted = [
        'Microsoft Guy', 'Microsoft David', 'Google UK English Male',
        'Google US English', 'Daniel', 'Alex',
    ];
    for (const name of wanted) {
        const v = voices.find(x => x.name.includes(name));
        if (v) return v;
    }
    return voices.find(v => v.lang.startsWith('en')) || voices[0];
}

if ('speechSynthesis' in window) {
    speechSynthesis.onvoiceschanged = () => {
        preferredVoice = pickVoice();
        voicesLoaded = true;
    };
    preferredVoice = pickVoice(); // try immediately

    speakerBtn.addEventListener('click', () => {
        speakOn = !speakOn;
        speakerBtn.dataset.on = speakOn;
        speakerBtn.title = speakOn ? 'Voice responses ON — click to disable' : 'Click to speak responses aloud';
        if (!speakOn) speechSynthesis.cancel();
    });
} else {
    speakerBtn.disabled = true;
    speakerBtn.title = 'Browser does not support speech synthesis';
}

function speakText(text) {
    // No speaker on, or nothing to say — but in hands-free mode we still
    // need to chain to the next listening turn.
    if (!speakOn || !text) {
        if (handsFree) scheduleHandsFreeListen();
        return;
    }
    try {
        speechSynthesis.cancel();
        const u = new SpeechSynthesisUtterance(text);
        if (preferredVoice) u.voice = preferredVoice;
        u.rate = 1.05;
        u.pitch = 0.95;
        u.onend = () => {
            if (handsFree) scheduleHandsFreeListen();
        };
        u.onerror = () => {
            if (handsFree) scheduleHandsFreeListen();
        };
        speechSynthesis.speak(u);
    } catch (e) {
        console.warn('TTS error:', e);
        if (handsFree) scheduleHandsFreeListen();
    }
}

/* ── Hands-free conversation loop ──────────────────────────────────── *
 * Toggle on:
 *   - Force speaker ON so we can hear responses
 *   - Start listening
 *   - When recognition ends, sendMessage fires (existing onend handler)
 *   - When TTS finishes speaking the response, restart listening
 *   - Loop until toggle off
 */
let handsFree = false;
let handsFreeTimer = null;
let consecutiveEmptyCaptures = 0;
const MAX_EMPTY_LOOPS = 5;

function scheduleHandsFreeListen() {
    if (!handsFree) return;
    if (handsFreeTimer) clearTimeout(handsFreeTimer);
    // 700ms gap — long enough that speakers have finished bleeding the last
    // syllable into the mic, short enough to feel responsive.
    handsFreeTimer = setTimeout(startHandsFreeListen, 700);
}

function transcriptIsEcho(transcript) {
    // Compare against the most recent assistant message — if too many words
    // overlap, the mic almost certainly captured Jarvis's own voice instead
    // of the user.
    if (!history.length) return false;
    const last = [...history].reverse().find(m => m.role === 'assistant');
    if (!last) return false;

    const tokenize = (s) => new Set(
        s.toLowerCase()
         .replace(/[^a-z0-9' ]/g, ' ')
         .split(/\s+/)
         .filter(w => w.length > 3)
    );
    const trWords = tokenize(transcript);
    if (trWords.size === 0) return false;
    const respWords = tokenize(last.content);
    let overlap = 0;
    for (const w of trWords) if (respWords.has(w)) overlap++;
    return overlap / trWords.size > 0.55;
}

function startHandsFreeListen() {
    if (!handsFree || !recognition || busy || listening) return;

    // Hard guard: if TTS is still speaking, defer until it finishes for real.
    // The 700ms onend buffer plus this active check gives clean separation
    // between Jarvis's voice ending and the mic re-opening.
    if (speechSynthesis && speechSynthesis.speaking) {
        handsFreeTimer = setTimeout(startHandsFreeListen, 200);
        return;
    }

    try {
        inputEl.value = '';
        recognition.start();
        listening = true;
        micBtn.classList.add('listening');
    } catch (e) {
        // Recognition may be in a transitional state; retry shortly.
        handsFreeTimer = setTimeout(startHandsFreeListen, 500);
    }
}

if (recognition && 'speechSynthesis' in window) {
    handsFreeBtn.addEventListener('click', () => {
        handsFree = !handsFree;
        handsFreeBtn.dataset.on = handsFree;
        handsFreeBtn.title = handsFree
            ? 'Hands-free conversation ON — click to stop'
            : 'Hands-free conversation — auto-listen, speak, repeat';

        if (handsFree) {
            consecutiveEmptyCaptures = 0;
            // Force speaker on so we can hear replies.
            if (!speakOn) speakerBtn.click();
            startHandsFreeListen();
        } else {
            if (handsFreeTimer) clearTimeout(handsFreeTimer);
            speechSynthesis.cancel();
            if (recognition && listening) recognition.stop();
            consecutiveEmptyCaptures = 0;
        }
    });
} else {
    handsFreeBtn.disabled = true;
    handsFreeBtn.title = 'Browser must support both speech recognition and synthesis';
}

// Hook TTS into sendMessage by wrapping the existing finally-step
const _origSend = sendMessage;
sendMessage = async function(message) {
    const beforeLen = history.length;
    await _origSend(message);
    // After completion, history should have a new assistant entry — speak it.
    const newAssistant = history.slice(beforeLen).find(m => m.role === 'assistant');
    if (newAssistant) speakText(newAssistant.content);
};
