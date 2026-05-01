import { useState, useEffect, useRef, useCallback } from "react";
import Editor from "@monaco-editor/react";
import "katex/dist/katex.min.css";
import katex from "katex";
import ProjectsPage from "./Projects.jsx";
import "./App.css";

const API = "http://localhost:3003/api";

const DEFAULT_TEX = `\\documentclass[11pt,a4paper]{article}
\\usepackage{amsmath,amssymb,amsthm}
\\usepackage{hyperref}
\\usepackage{geometry}
\\geometry{margin=1in}

\\title{Your Paper Title}
\\author{Sameer Pant}
\\date{\\today}

\\begin{document}
\\maketitle

\\begin{abstract}
Your abstract here.
\\end{abstract}

\\section{Introduction}
Start writing...

\\end{document}
`;

const QUOTES = [
  "The universe is not only queerer than we suppose, but queerer than we can suppose. -- J.B.S. Haldane",
  "Not only does God play dice, but He sometimes throws them where they cannot be seen. -- Stephen Hawking",
  "The first principle is that you must not fool yourself -- and you are the easiest person to fool. -- Richard Feynman",
  "Spacetime tells matter how to move; matter tells spacetime how to curve. -- John Wheeler",
  "What I cannot create, I do not understand. -- Richard Feynman",
  "The eternal mystery of the world is its comprehensibility. -- Albert Einstein",
  "Reality is merely an illusion, albeit a very persistent one. -- Albert Einstein",
  "Anyone who is not shocked by quantum theory has not understood it. -- Niels Bohr",
  "We are a way for the cosmos to know itself. -- Carl Sagan",
  "The more you see how strangely Nature behaves, the harder it is to make a model that explains even the simplest phenomena. -- Richard Feynman",
];

// ── Shared: render chat content with KaTeX ──────────────────────────────
function renderContent(content) {
  let html = content;
  html = html.replace(/\$\$([\s\S]*?)\$\$/g, (_, m) => {
    try { return `<div class="math-display">${katex.renderToString(m.trim(), { displayMode: true, throwOnError: false })}</div>`; }
    catch { return m; }
  });
  html = html.replace(/\$([^$]+?)\$/g, (_, m) => {
    try { return katex.renderToString(m.trim(), { displayMode: false, throwOnError: false }); }
    catch { return m; }
  });
  html = html.replace(/```(\w*)\n([\s\S]*?)```/g, '<pre class="code-block"><code>$2</code></pre>');
  html = html.replace(/`([^`]+)`/g, "<code>$1</code>");
  html = html.replace(/\n/g, "<br>");
  return html;
}

// ── Dashboard ──────────────────────────────────────────────────────────
function Dashboard({ files, onOpenFile, onNewFile, onGoToTab }) {
  const [quote] = useState(() => QUOTES[Math.floor(Math.random() * QUOTES.length)]);
  const [time, setTime] = useState(new Date());

  useEffect(() => {
    const t = setInterval(() => setTime(new Date()), 1000);
    return () => clearInterval(t);
  }, []);

  const hours = time.getHours().toString().padStart(2, "0");
  const mins = time.getMinutes().toString().padStart(2, "0");
  const secs = time.getSeconds().toString().padStart(2, "0");
  const dateStr = time.toLocaleDateString("en-US", { weekday: "long", year: "numeric", month: "long", day: "numeric" });

  return (
    <div className="dashboard">
      <div className="dash-bg-grid" />
      <div className="dash-hero">
        <div className="dash-clock">{hours}:{mins}:{secs}</div>
        <div className="dash-date">{dateStr}</div>
        <h1 className="dash-title">
          <span className="dash-greeting">Welcome back,</span>
          <span className="dash-name">Sameer</span>
        </h1>
        <p className="dash-subtitle">Physicist. Explorer of Reality. Decoder of the Cosmos.</p>
        <div className="dash-quote">"{quote.split(" -- ")[0]}"<span className="dash-quote-author"> -- {quote.split(" -- ")[1]}</span></div>
      </div>

      <div className="dash-panels">
        <div className="dash-panel dash-mission">
          <div className="panel-icon">///</div>
          <h3>MISSION BRIEF</h3>
          <p>You are probing the deepest structures of spacetime -- tracing quantum fields beyond event horizons, decoding Bogoliubov transformations, and mapping the semiclassical geometry of black hole interiors. The singularity awaits.</p>
        </div>
        <div className="dash-panel dash-quick">
          <div className="panel-icon">&gt;_</div>
          <h3>QUICK LAUNCH</h3>
          <div className="dash-actions">
            <button onClick={() => onGoToTab("latex")}><span className="action-icon">W</span><span>Write Paper</span></button>
            <button onClick={() => onGoToTab("projects")}><span className="action-icon">R</span><span>Research</span></button>
            <button onClick={() => onGoToTab("jarvis")}><span className="action-icon">J</span><span>JARVIS</span></button>
            <button onClick={onNewFile}><span className="action-icon">+</span><span>New Paper</span></button>
          </div>
        </div>
        <div className="dash-panel dash-files">
          <div className="panel-icon">[]</div>
          <h3>RESEARCH FILES</h3>
          {files.length === 0 ? (
            <p className="dash-empty">No papers yet. Start your first manuscript.</p>
          ) : (
            <div className="dash-file-list">
              {files.map((f) => (
                <button key={f} onClick={() => onOpenFile(f)} className="dash-file-item">
                  <span className="file-dot" /><span>{f}.tex</span>
                </button>
              ))}
            </div>
          )}
        </div>
      </div>

      <div className="dash-footer-line">
        <span>SYSTEM STATUS: NOMINAL</span>
        <span>FIELD THEORY ENGINE v2.0</span>
        <span>SECTOR: QUANTUM GRAVITY</span>
      </div>
    </div>
  );
}

// ── LaTeX Preview ──────────────────────────────────────────────────────
function Preview({ tex }) {
  const ref = useRef();
  useEffect(() => {
    if (!ref.current) return;
    let body = tex;
    const beginDoc = tex.indexOf("\\begin{document}");
    const endDoc = tex.indexOf("\\end{document}");
    if (beginDoc !== -1) body = tex.slice(beginDoc + 16, endDoc !== -1 ? endDoc : undefined);
    let html = body;
    html = html.replace(/\$\$([\s\S]*?)\$\$/g, (_, m) => { try { return `<div class="math-display">${katex.renderToString(m.trim(), { displayMode: true, throwOnError: false })}</div>`; } catch { return `<div class="math-error">${m}</div>`; } });
    html = html.replace(/\\\[([\s\S]*?)\\\]/g, (_, m) => { try { return `<div class="math-display">${katex.renderToString(m.trim(), { displayMode: true, throwOnError: false })}</div>`; } catch { return `<div class="math-error">${m}</div>`; } });
    html = html.replace(/\\begin\{(equation|align|aligned|gather)\*?\}([\s\S]*?)\\end\{\1\*?\}/g, (_, env, m) => { let math = m.trim(); if (env === "align" || env === "aligned") math = `\\begin{aligned}${m}\\end{aligned}`; try { return `<div class="math-display">${katex.renderToString(math, { displayMode: true, throwOnError: false })}</div>`; } catch { return `<div class="math-error">${m}</div>`; } });
    html = html.replace(/\$([^$]+?)\$/g, (_, m) => { try { return katex.renderToString(m.trim(), { displayMode: false, throwOnError: false }); } catch { return m; } });
    html = html.replace(/\\section\*?\{(.*?)\}/g, '<h2 class="sec">$1</h2>');
    html = html.replace(/\\subsection\*?\{(.*?)\}/g, '<h3 class="subsec">$1</h3>');
    html = html.replace(/\\title\{(.*?)\}/g, '<h1 class="doc-title">$1</h1>');
    html = html.replace(/\\author\{(.*?)\}/g, '<p class="author">$1</p>');
    html = html.replace(/\\date\{.*?\}/g, "");
    html = html.replace(/\\maketitle/g, "");
    html = html.replace(/\\begin\{abstract\}([\s\S]*?)\\end\{abstract\}/g, '<div class="abstract"><b>Abstract.</b> $1</div>');
    html = html.replace(/\\begin\{itemize\}([\s\S]*?)\\end\{itemize\}/g, (_, items) => { const lis = items.split("\\item").filter(Boolean).map(i => `<li>${i.trim()}</li>`).join(""); return `<ul>${lis}</ul>`; });
    html = html.replace(/\\textbf\{(.*?)\}/g, "<b>$1</b>");
    html = html.replace(/\\textit\{(.*?)\}/g, "<i>$1</i>");
    html = html.replace(/\\emph\{(.*?)\}/g, "<em>$1</em>");
    html = html.replace(/\\cite\{.*?\}/g, "[ref]");
    html = html.replace(/\\label\{.*?\}/g, "");
    html = html.replace(/\\ref\{.*?\}/g, "[ref]");
    html = html.replace(/\\begin\{figure\}[\s\S]*?\\end\{figure\}/g, '<div class="figure-placeholder">[Figure]</div>');
    html = html.replace(/\\begin\{thebibliography\}[\s\S]*?\\end\{thebibliography\}/g, "");
    html = html.replace(/\\footnote\{.*?\}/g, "");
    html = html.replace(/\\thanks\{.*?\}/g, "");
    html = html.replace(/\\[a-zA-Z]+\{.*?\}/g, "");
    html = html.replace(/\\[a-zA-Z]+/g, "");
    html = html.replace(/\n\n+/g, "</p><p>");
    html = `<p>${html}</p>`;
    ref.current.innerHTML = html;
  }, [tex]);
  return <div className="preview-content" ref={ref} />;
}

// ── GPT Chat (full page) ───────────────────────────────────────────────
function ChatPage({ apiKey, onSetKey }) {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [model, setModel] = useState("gpt-4o");
  const bottomRef = useRef();

  const send = async () => {
    if (!input.trim() || !apiKey) return;
    const userMsg = { role: "user", content: input };
    const newMessages = [...messages, userMsg];
    setMessages(newMessages);
    setInput("");
    setLoading(true);
    try {
      const res = await fetch(`${API}/chat`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ messages: newMessages, apiKey, model }),
      });
      const data = await res.json();
      if (data.error) throw new Error(data.error);
      setMessages([...newMessages, { role: "assistant", content: data.reply }]);
    } catch (err) {
      setMessages([...newMessages, { role: "assistant", content: `Error: ${err.message}` }]);
    }
    setLoading(false);
  };

  useEffect(() => { bottomRef.current?.scrollIntoView({ behavior: "smooth" }); }, [messages]);

  return (
    <div className="chat-page">
      <div className="chat-page-header">
        <div className="chat-page-title">
          <span className="chat-icon">&gt;_</span>
          <span>NEURAL INTERFACE // GPT PHYSICS ASSISTANT</span>
        </div>
        <div className="chat-page-controls">
          <select value={model} onChange={(e) => setModel(e.target.value)} className="model-select">
            <option value="gpt-5.4-pro">GPT-5.4 Pro</option>
            <option value="gpt-5.4">GPT-5.4</option>
            <option value="gpt-5.4-mini">GPT-5.4 Mini</option>
            <option value="o3">o3</option>
            <option value="o4-mini">o4-mini</option>
            <option value="o1-pro">o1-pro</option>
            <option value="gpt-4.1">GPT-4.1</option>
            <option value="gpt-4o">GPT-4o</option>
            <option value="gpt-4o-mini">GPT-4o Mini</option>
            <option value="o3-mini">o3-mini</option>
          </select>
          <button onClick={() => setMessages([])} className="btn btn-sm">Clear</button>
        </div>
      </div>
      <div className="chat-page-messages">
        {messages.length === 0 && (
          <div className="chat-page-empty">
            <div className="chat-empty-icon">//</div>
            <h2>UPLINK ESTABLISHED</h2>
            <p>Ask about quantum field theory, general relativity, Feynman diagrams, renormalization, path integrals, or anything physics.</p>
            {!apiKey && (
              <div className="chat-key-prompt">
                <p>Set your OpenAI API key to begin:</p>
                <div className="chat-key-input">
                  <input type="password" placeholder="sk-..." onKeyDown={(e) => { if (e.key === "Enter") onSetKey(e.target.value); }} />
                  <button onClick={(e) => onSetKey(e.target.previousSibling.value)}>Connect</button>
                </div>
              </div>
            )}
          </div>
        )}
        {messages.map((m, i) => (
          <div key={i} className={`chat-msg ${m.role}`}>
            <div className="msg-avatar">{m.role === "user" ? "SP" : "AI"}</div>
            <div className="msg-body">
              <div className="msg-role">{m.role === "user" ? "SAMEER" : "GPT"}</div>
              <div className="msg-content" dangerouslySetInnerHTML={{ __html: renderContent(m.content) }} />
            </div>
          </div>
        ))}
        {loading && <div className="chat-msg assistant"><div className="msg-avatar">AI</div><div className="msg-body"><div className="msg-role">GPT</div><div className="msg-content typing">Processing quantum fluctuations...</div></div></div>}
        <div ref={bottomRef} />
      </div>
      <div className="chat-page-input">
        <textarea value={input} onChange={(e) => setInput(e.target.value)}
          onKeyDown={(e) => { if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); send(); } }}
          placeholder={apiKey ? "Ask about physics, equations, derivations..." : "Set your API key first"}
          disabled={!apiKey} rows={2} />
        <button onClick={send} disabled={!apiKey || loading} className="send-btn">{loading ? "..." : "TRANSMIT"}</button>
      </div>
    </div>
  );
}

// ── Claude Chat (full page) ─────────────────────────────────────────────
function ClaudePage({ claudeKey, onSetClaudeKey }) {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [model, setModel] = useState("claude-sonnet-4-6");
  const bottomRef = useRef();

  const send = async () => {
    if (!input.trim() || !claudeKey) return;
    const userMsg = { role: "user", content: input };
    const newMessages = [...messages, userMsg];
    setMessages(newMessages);
    setInput("");
    setLoading(true);
    try {
      const res = await fetch(`${API}/claude`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ messages: newMessages, apiKey: claudeKey, model }),
      });
      const data = await res.json();
      if (data.error) throw new Error(data.error);
      setMessages([...newMessages, { role: "assistant", content: data.reply }]);
    } catch (err) {
      setMessages([...newMessages, { role: "assistant", content: `Error: ${err.message}` }]);
    }
    setLoading(false);
  };

  useEffect(() => { bottomRef.current?.scrollIntoView({ behavior: "smooth" }); }, [messages]);

  return (
    <div className="chat-page claude-theme">
      <div className="chat-page-header">
        <div className="chat-page-title">
          <span className="chat-icon claude-icon">C</span>
          <span>ANTHROPIC LINK // CLAUDE PHYSICS ASSISTANT</span>
        </div>
        <div className="chat-page-controls">
          <select value={model} onChange={(e) => setModel(e.target.value)} className="model-select">
            <option value="claude-opus-4-6">Claude Opus 4.6</option>
            <option value="claude-sonnet-4-6">Claude Sonnet 4.6</option>
            <option value="claude-haiku-4-5-20251001">Claude Haiku 4.5</option>
          </select>
          <button onClick={() => setMessages([])} className="btn btn-sm">Clear</button>
        </div>
      </div>
      <div className="chat-page-messages">
        {messages.length === 0 && (
          <div className="chat-page-empty">
            <div className="chat-empty-icon claude-icon-big">C</div>
            <h2>CLAUDE ONLINE</h2>
            <p>Claude excels at careful reasoning, long-form writing, and nuanced physics explanations.</p>
            <p>Great for paper reviews, proof checking, and exploring new ideas.</p>
            {!claudeKey && (
              <div className="chat-key-prompt">
                <p>Set your Anthropic API key to begin:</p>
                <div className="chat-key-input">
                  <input type="password" placeholder="sk-ant-..." onKeyDown={(e) => { if (e.key === "Enter") onSetClaudeKey(e.target.value); }} />
                  <button onClick={(e) => onSetClaudeKey(e.target.previousSibling.value)} className="claude-connect-btn">Connect</button>
                </div>
              </div>
            )}
          </div>
        )}
        {messages.map((m, i) => (
          <div key={i} className={`chat-msg ${m.role}`}>
            <div className={`msg-avatar ${m.role === "assistant" ? "claude-avatar" : ""}`}>{m.role === "user" ? "SP" : "C"}</div>
            <div className="msg-body">
              <div className="msg-role">{m.role === "user" ? "SAMEER" : "CLAUDE"}</div>
              <div className="msg-content" dangerouslySetInnerHTML={{ __html: renderContent(m.content) }} />
            </div>
          </div>
        ))}
        {loading && <div className="chat-msg assistant"><div className="msg-avatar claude-avatar">C</div><div className="msg-body"><div className="msg-role">CLAUDE</div><div className="msg-content typing">Reasoning through the fabric of spacetime...</div></div></div>}
        <div ref={bottomRef} />
      </div>
      <div className="chat-page-input">
        <textarea value={input} onChange={(e) => setInput(e.target.value)}
          onKeyDown={(e) => { if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); send(); } }}
          placeholder={claudeKey ? "Ask Claude about physics, proofs, papers..." : "Set your Anthropic API key first"}
          disabled={!claudeKey} rows={2} />
        <button onClick={send} disabled={!claudeKey || loading} className="send-btn claude-send">{loading ? "..." : "TRANSMIT"}</button>
      </div>
    </div>
  );
}

// ── JARVIS Voice Agent ──────────────────────────────────────────────────
function JarvisPage({ apiKey, claudeKey }) {
  const [messages, setMessages] = useState([]);
  const [listening, setListening] = useState(false);
  const [speaking, setSpeaking] = useState(false);
  const [loading, setLoading] = useState(false);
  const [transcript, setTranscript] = useState("");
  const [model, setModel] = useState("gpt-4o-mini");
  const [brain] = useState("agent");
  const [toolsUsed, setToolsUsed] = useState([]);
  const [wakeWordActive, setWakeWordActive] = useState(false);
  const [manualInput, setManualInput] = useState("");

  const recognitionRef = useRef(null);
  const audioRef = useRef(null);
  const bottomRef = useRef();

  const busyRef = useRef(false);
  const speakingRef = useRef(false);

  // Use refs to avoid stale closures in speech recognition callbacks
  const wakeRef = useRef(false);
  const listeningRef = useRef(false);
  const messagesRef = useRef([]);
  const modelRef = useRef("gpt-4o");
  const apiKeyRef = useRef(apiKey);

  useEffect(() => { wakeRef.current = wakeWordActive; }, [wakeWordActive]);
  useEffect(() => { listeningRef.current = listening; }, [listening]);
  useEffect(() => { messagesRef.current = messages; }, [messages]);
  useEffect(() => { modelRef.current = model; }, [model]);
  const brainRef = useRef("gpt");
  const claudeKeyRef = useRef(claudeKey);
  useEffect(() => { apiKeyRef.current = apiKey; }, [apiKey]);
  useEffect(() => { brainRef.current = brain; }, [brain]);
  useEffect(() => { claudeKeyRef.current = claudeKey; }, [claudeKey]);

  const handleVoiceInput = useCallback(async (text) => {
    if (!text || busyRef.current) return;
    busyRef.current = true;
    const userMsg = { role: "user", content: text };
    const newMessages = [...messagesRef.current, userMsg];
    setMessages(newMessages);
    setLoading(true);
    setToolsUsed([]);

    const endpoint = `${API}/jarvis-agent`;
    const payload = { messages: newMessages, apiKey: apiKeyRef.current, model: "gpt-4o-mini", noTts: true };

    try {
      // Step 1: Get text response fast (no TTS)
      const res = await fetch(endpoint, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      const data = await res.json();
      if (data.error) throw new Error(data.error);

      setMessages([...newMessages, { role: "assistant", content: data.reply }]);
      if (data.tools_used) setToolsUsed(data.tools_used);
      setLoading(false);

      // Stop mic while speaking
      setSpeaking(true);
      speakingRef.current = true;
      try { recognitionRef.current?.abort(); } catch {}
      try { recognitionRef.current?.stop(); } catch {}

      const onSpeechDone = () => {
        setSpeaking(false);
        speakingRef.current = false;
        setWakeWordActive(true);
        wakeRef.current = true;
        if (listeningRef.current) {
          setTimeout(() => { try { recognitionRef.current?.start(); } catch {} }, 1000);
        }
      };

      // Start fetching OpenAI TTS immediately (in parallel with showing text)
      fetch(`${API}/tts`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ text: data.reply, voice: "onyx", apiKey: apiKeyRef.current }),
      }).then(async (ttsRes) => {
        if (!ttsRes.ok) throw new Error("TTS failed");
        const blob = await ttsRes.blob();
        const audio = new Audio(URL.createObjectURL(blob));
        audioRef.current = audio;
        audio.onended = onSpeechDone;
        audio.play();
      }).catch(() => {
        // Fallback to browser TTS if OpenAI fails
        const utterance = new SpeechSynthesisUtterance(data.reply);
        utterance.rate = 1.05;
        utterance.pitch = 0.95;
        utterance.onend = onSpeechDone;
        window.speechSynthesis.speak(utterance);
      });
    } catch (err) {
      setMessages([...newMessages, { role: "assistant", content: `Error: ${err.message}` }]);
    }
    setLoading(false);
    busyRef.current = false;
  }, []);

  // Setup speech recognition ONCE
  useEffect(() => {
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SpeechRecognition) {
      console.warn("SpeechRecognition not supported");
      return;
    }
    const recognition = new SpeechRecognition();
    recognition.continuous = true;
    recognition.interimResults = true;
    recognition.lang = "en-US";

    recognition.onresult = (event) => {
      let interim = "";
      let finalText = "";
      for (let i = event.resultIndex; i < event.results.length; i++) {
        const t = event.results[i][0].transcript;
        if (event.results[i].isFinal) {
          finalText += t;
        } else {
          interim += t;
        }
      }

      setTranscript(interim);

      if (finalText) {
        const lower = finalText.toLowerCase().trim();
        console.log("Speech final:", lower, "wakeActive:", wakeRef.current);

        if (wakeRef.current) {
          handleVoiceInput(finalText.trim());
          setTranscript("");
        } else if (lower.includes("jarvis")) {
          setWakeWordActive(true);
          wakeRef.current = true;
          const afterWake = lower.replace(/^.*?jarvis\s*/, "").trim();
          if (afterWake.length > 3) {
            handleVoiceInput(afterWake);
          }
          setTranscript("");
          setTimeout(() => { setWakeWordActive(false); wakeRef.current = false; }, 30000);
        }
      }
    };

    recognition.onerror = (e) => {
      console.warn("Speech error:", e.error);
      if (listeningRef.current && !speakingRef.current && e.error !== "aborted") {
        setTimeout(() => { try { recognition.start(); } catch {} }, 500);
      }
    };

    recognition.onend = () => {
      // Do NOT restart if JARVIS is speaking -- we'll restart after audio ends
      if (listeningRef.current && !speakingRef.current) {
        setTimeout(() => { try { recognition.start(); } catch {} }, 200);
      }
    };

    recognitionRef.current = recognition;
    return () => { try { recognition.stop(); } catch {} };
  }, [handleVoiceInput]);

  const toggleListening = () => {
    if (listening) {
      setListening(false);
      listeningRef.current = false;
      setWakeWordActive(false);
      wakeRef.current = false;
      try { recognitionRef.current?.stop(); } catch {}
    } else {
      setListening(true);
      listeningRef.current = true;
      try { recognitionRef.current?.start(); } catch {}
    }
  };

  const sendManual = () => {
    if (manualInput.trim()) {
      handleVoiceInput(manualInput.trim());
      setManualInput("");
    }
  };

  useEffect(() => { bottomRef.current?.scrollIntoView({ behavior: "smooth" }); }, [messages]);

  const stopAudio = () => {
    if (audioRef.current) { audioRef.current.pause(); audioRef.current.currentTime = 0; setSpeaking(false); }
  };

  return (
    <div className="jarvis-page">
      <div className="jarvis-header">
        <div className="jarvis-title">
          <span className="jarvis-icon">J</span>
          <span>J.A.R.V.I.S. // VOICE RESEARCH INTERFACE</span>
        </div>
        <div className="chat-page-controls">
          <span className="agent-badge">AGENT</span>
        </div>
      </div>

      <div className="jarvis-center">
        <div className={`jarvis-orb ${listening ? "listening" : ""} ${speaking ? "speaking" : ""} ${wakeWordActive ? "active" : ""} ${loading ? "thinking" : ""}`}>
          <div className="orb-ring ring-1" />
          <div className="orb-ring ring-2" />
          <div className="orb-ring ring-3" />
          <div className="orb-core">
            {loading ? (brain === "agent" ? "EXECUTING" : "THINKING") : speaking ? "SPEAKING" : wakeWordActive ? "READY" : listening ? 'SAY "JARVIS"' : "OFFLINE"}
          </div>
        </div>

        {transcript && <div className="jarvis-transcript">"{transcript}"</div>}

        <div className="jarvis-controls">
          <button onClick={toggleListening} className={`jarvis-mic-btn ${listening ? "active" : ""}`}>
            {listening ? "STOP LISTENING" : "START LISTENING"}
          </button>
          {speaking && <button onClick={stopAudio} className="jarvis-stop-btn">STOP SPEAKING</button>}
        </div>

        <div className="jarvis-hint">
          {!listening && "Click to start. Then say \"Jarvis\" followed by your question."}
          {listening && !wakeWordActive && 'Listening for wake word: "Jarvis" or "Hey Jarvis"'}
          {wakeWordActive && "JARVIS is active. Speak your command, sir."}
        </div>
      </div>

      <div className="jarvis-log">
        {messages.map((m, i) => (
          <div key={i} className={`jarvis-msg ${m.role}`}>
            <span className="jarvis-msg-role">{m.role === "user" ? "SAMEER" : "JARVIS"}</span>
            <span className="jarvis-msg-text" dangerouslySetInnerHTML={{ __html: renderContent(m.content) }} />
          </div>
        ))}
        {toolsUsed.length > 0 && (
          <div className="jarvis-tools">
            <span className="tools-label">TOOLS USED:</span>
            {toolsUsed.map((t, i) => <div key={i} className="tool-entry">{t}</div>)}
          </div>
        )}
        <div ref={bottomRef} />
      </div>

      <div className="jarvis-text-input">
        <textarea value={manualInput} onChange={(e) => setManualInput(e.target.value)}
          onKeyDown={(e) => { if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); sendManual(); } }}
          placeholder="Or type here..." rows={1} />
        <button onClick={sendManual} disabled={loading} className="send-btn">{loading ? "..." : "SEND"}</button>
      </div>
    </div>
  );
}

// ── Research Library Tab ──────────────────────────────────────────────
function ResearchPage({ apiKey, claudeKey }) {
  const [papers, setPapers] = useState([]);
  const [activePaper, setActivePaper] = useState(null); // {meta, pages}
  const [pdfUrl, setPdfUrl] = useState(null);
  const [currentPage, setCurrentPage] = useState(1);
  const [notes, setNotes] = useState({});       // {pageNum: "note text"}
  const [bookmarks, setBookmarks] = useState([]); // [pageNum, ...]
  const [uploading, setUploading] = useState(false);
  const [chatMessages, setChatMessages] = useState([]);
  const [chatInput, setChatInput] = useState("");
  const [chatLoading, setChatLoading] = useState(false);
  const [chatModel, setChatModel] = useState("gpt-4o");
  const [chatEngine, setChatEngine] = useState("openai");
  const [showChat, setShowChat] = useState(false);
  const fileInputRef = useRef();
  const chatBottomRef = useRef();
  const readerRef = useRef();

  const loadPapers = async () => {
    try {
      const res = await fetch(`${API}/library/papers`);
      const data = await res.json();
      setPapers(data.papers || []);
    } catch {}
  };

  useEffect(() => { loadPapers(); }, []);

  const uploadPaper = async (e) => {
    const file = e.target.files[0];
    if (!file) return;
    setUploading(true);
    const form = new FormData();
    form.append("file", file);
    try {
      await fetch(`${API}/library/upload`, { method: "POST", body: form });
      await loadPapers();
    } catch {}
    setUploading(false);
    e.target.value = "";
  };

  const openPaper = async (filename) => {
    try {
      const res = await fetch(`${API}/library/paper/${filename}`);
      const data = await res.json();
      setActivePaper(data);
      setPdfUrl(`${API}/library/paper/${filename}/pdf`);
      setCurrentPage(1);
      setChatMessages([]);
      // Load progress
      const progRes = await fetch(`${API}/library/progress/${filename}`);
      const prog = await progRes.json();
      setCurrentPage(prog.currentPage || 1);
      setNotes(prog.notes || {});
      setBookmarks(prog.bookmarks || []);
    } catch {}
  };

  const deletePaper = async (filename) => {
    await fetch(`${API}/library/delete/${filename}`, { method: "DELETE" });
    if (activePaper?.meta?.filename === filename) setActivePaper(null);
    loadPapers();
  };

  // Save progress whenever page/notes/bookmarks change
  useEffect(() => {
    if (!activePaper) return;
    const timer = setTimeout(() => {
      fetch(`${API}/library/progress/${activePaper.meta.filename}`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ currentPage, notes, bookmarks }),
      }).catch(() => {});
    }, 500);
    return () => clearTimeout(timer);
  }, [currentPage, notes, bookmarks, activePaper]);

  const toggleBookmark = (page) => {
    setBookmarks((b) => b.includes(page) ? b.filter((p) => p !== page) : [...b, page].sort((a, b) => a - b));
  };

  const sendChat = async () => {
    if (!chatInput.trim()) return;
    const userMsg = { role: "user", content: chatInput };
    const newMsgs = [...chatMessages, userMsg];
    setChatMessages(newMsgs);
    setChatInput("");
    setChatLoading(true);
    try {
      const res = await fetch(`${API}/chat-with-paper`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          messages: newMsgs,
          apiKey,
          claudeKey,
          model: chatModel,
          engine: chatEngine,
          paperFilename: activePaper?.meta?.filename || "",
          currentPage,
        }),
      });
      const data = await res.json();
      if (data.error) throw new Error(data.error);
      setChatMessages([...newMsgs, { role: "assistant", content: data.reply }]);
    } catch (err) {
      setChatMessages([...newMsgs, { role: "assistant", content: `Error: ${err.message}` }]);
    }
    setChatLoading(false);
  };

  useEffect(() => { chatBottomRef.current?.scrollIntoView({ behavior: "smooth" }); }, [chatMessages]);

  // Scroll reader to current page
  useEffect(() => {
    if (readerRef.current) {
      const el = readerRef.current.querySelector(`[data-page="${currentPage}"]`);
      if (el) el.scrollIntoView({ behavior: "smooth", block: "start" });
    }
  }, [currentPage]);

  const totalPages = activePaper?.meta?.pages || 0;

  if (!activePaper) {
    return (
      <div className="research-page">
        <div className="research-header">
          <div className="chat-page-title">
            <span className="chat-icon research-icon">R</span>
            <span>RESEARCH LIBRARY // PAPER STUDY SYSTEM</span>
          </div>
          <button onClick={() => fileInputRef.current?.click()} disabled={uploading} className="btn btn-compile">
            {uploading ? "UPLOADING..." : "UPLOAD PDF"}
          </button>
          <input ref={fileInputRef} type="file" accept=".pdf" onChange={uploadPaper} style={{ display: "none" }} />
        </div>
        <div className="research-grid">
          {papers.length === 0 && (
            <div className="chat-page-empty">
              <div className="chat-empty-icon research-icon">R</div>
              <h2>NO PAPERS YET</h2>
              <p>Upload a research paper PDF to begin studying. Your GPT and Claude assistants will track what you're reading.</p>
            </div>
          )}
          {papers.map((p) => (
            <div key={p.filename} className="research-card" onClick={() => openPaper(p.filename)}>
              <div className="research-card-icon">PDF</div>
              <div className="research-card-info">
                <div className="research-card-title">{p.title}</div>
                {p.author && <div className="research-card-author">{p.author}</div>}
                <div className="research-card-meta">{p.pages} pages | {p.size_kb} KB</div>
              </div>
              <button className="research-card-del" onClick={(e) => { e.stopPropagation(); deletePaper(p.filename); }} title="Delete">x</button>
            </div>
          ))}
        </div>
      </div>
    );
  }

  // Active paper view: reader + chat
  const currentPageData = activePaper.pages.find((p) => p.page === currentPage);

  return (
    <div className="research-page research-study">
      <div className="research-header">
        <button onClick={() => setActivePaper(null)} className="btn btn-sm">BACK</button>
        <div className="research-study-title">{activePaper.meta.title}</div>
        <div className="research-page-nav">
          <button onClick={() => setCurrentPage(Math.max(1, currentPage - 1))} disabled={currentPage <= 1} className="btn btn-sm">PREV</button>
          <span className="research-page-num">Page {currentPage} / {totalPages}</span>
          <button onClick={() => setCurrentPage(Math.min(totalPages, currentPage + 1))} disabled={currentPage >= totalPages} className="btn btn-sm">NEXT</button>
          <button onClick={() => toggleBookmark(currentPage)} className={`btn btn-sm ${bookmarks.includes(currentPage) ? "bookmarked" : ""}`}>
            {bookmarks.includes(currentPage) ? "BOOKMARKED" : "BOOKMARK"}
          </button>
          <button onClick={() => setShowChat(!showChat)} className={`btn btn-sm ${showChat ? "active" : ""}`}>
            {showChat ? "HIDE CHAT" : "ASK AI"}
          </button>
        </div>
      </div>

      {bookmarks.length > 0 && (
        <div className="research-bookmarks">
          <span className="bookmarks-label">Bookmarks:</span>
          {bookmarks.map((b) => (
            <button key={b} onClick={() => setCurrentPage(b)} className={`bookmark-chip ${b === currentPage ? "active" : ""}`}>
              p.{b}
            </button>
          ))}
        </div>
      )}

      <div className="research-body">
        <div className="research-reader" ref={readerRef}>
          {pdfUrl && (
            <iframe
              src={`${pdfUrl}#page=${currentPage}`}
              className="pdf-viewer"
              title="PDF Viewer"
            />
          )}
          <div className="reader-notes">
            <textarea
              value={notes[currentPage] || ""}
              onChange={(e) => setNotes({ ...notes, [currentPage]: e.target.value })}
              placeholder={`Your notes for page ${currentPage}...`}
              rows={3}
            />
          </div>
        </div>

        {showChat && (
          <div className="research-chat">
            <div className="research-chat-header">
              <span>AI STUDY ASSISTANT</span>
              <div className="research-chat-controls">
                <select value={chatEngine} onChange={(e) => setChatEngine(e.target.value)} className="model-select">
                  <option value="openai">OpenAI</option>
                  <option value="claude">Claude</option>
                </select>
                <select value={chatModel} onChange={(e) => setChatModel(e.target.value)} className="model-select">
                  {chatEngine === "openai" ? (
                    <>
                      <option value="gpt-4o">GPT-4o</option>
                      <option value="gpt-4o-mini">GPT-4o Mini</option>
                      <option value="o3">o3</option>
                      <option value="o4-mini">o4-mini</option>
                    </>
                  ) : (
                    <>
                      <option value="claude-sonnet-4-6">Sonnet 4.6</option>
                      <option value="claude-opus-4-6">Opus 4.6</option>
                      <option value="claude-haiku-4-5-20251001">Haiku 4.5</option>
                    </>
                  )}
                </select>
                <button onClick={() => setChatMessages([])} className="btn btn-sm">Clear</button>
              </div>
            </div>
            <div className="research-chat-context">
              Reading: <b>{activePaper.meta.title}</b> — Page {currentPage}/{totalPages}
            </div>
            <div className="research-chat-messages">
              {chatMessages.length === 0 && (
                <div className="research-chat-hint">
                  Ask questions about what you're reading. The AI sees the current page and surrounding pages.
                </div>
              )}
              {chatMessages.map((m, i) => (
                <div key={i} className={`chat-msg ${m.role}`}>
                  <div className="msg-avatar">{m.role === "user" ? "SP" : "AI"}</div>
                  <div className="msg-body">
                    <div className="msg-role">{m.role === "user" ? "SAMEER" : "AI"}</div>
                    <div className="msg-content" dangerouslySetInnerHTML={{ __html: renderContent(m.content) }} />
                  </div>
                </div>
              ))}
              {chatLoading && <div className="chat-msg assistant"><div className="msg-avatar">AI</div><div className="msg-body"><div className="msg-role">AI</div><div className="msg-content typing">Analyzing the paper...</div></div></div>}
              <div ref={chatBottomRef} />
            </div>
            <div className="research-chat-input">
              <textarea value={chatInput} onChange={(e) => setChatInput(e.target.value)}
                onKeyDown={(e) => { if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); sendChat(); } }}
                placeholder="Ask about this section..." rows={2} />
              <button onClick={sendChat} disabled={chatLoading} className="send-btn">{chatLoading ? "..." : "ASK"}</button>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}

// ── LaTeX Tab with GPT Chat ──────────────────────────────────────────
function LatexTab({ tex, setTex, filename, setFilename, files, loadFile, save, compile, compiling, compileError, setCompileError, apiKey }) {
  const [showChat, setShowChat] = useState(false);
  const [chatMessages, setChatMessages] = useState([]);
  const [chatInput, setChatInput] = useState("");
  const [chatLoading, setChatLoading] = useState(false);
  const [selectedText, setSelectedText] = useState("");
  const [chatModel, setChatModel] = useState("gpt-4o-mini");
  const chatBottomRef = useRef();
  const previewRef = useRef();

  // Detect text selection in preview
  useEffect(() => {
    const handleSelection = () => {
      const sel = window.getSelection();
      const text = sel?.toString()?.trim();
      if (text && text.length > 2 && previewRef.current?.contains(sel?.anchorNode)) {
        setSelectedText(text);
      }
    };
    document.addEventListener("mouseup", handleSelection);
    return () => document.removeEventListener("mouseup", handleSelection);
  }, []);

  const askAboutSelection = () => {
    if (!selectedText) return;
    const prompt = `I've selected this from my LaTeX paper:\n\n"${selectedText}"\n\nPlease explain this, check for errors, or suggest improvements.`;
    setChatInput(prompt);
    setShowChat(true);
  };

  const sendChat = async () => {
    if (!chatInput.trim() || !apiKey) return;
    const userMsg = { role: "user", content: chatInput };
    const context = { role: "system", content: `You are helping physicist Sameer with his LaTeX paper. Here is the current paper:\n\n${tex.slice(0, 4000)}\n\nBe concise and precise. Use LaTeX notation when showing equations.` };
    const newMessages = [...chatMessages, userMsg];
    setChatMessages(newMessages);
    setChatInput("");
    setChatLoading(true);
    try {
      const res = await fetch(`${API}/chat`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ messages: [context, ...newMessages], apiKey, model: chatModel }),
      });
      const data = await res.json();
      if (data.error) throw new Error(data.error);
      setChatMessages([...newMessages, { role: "assistant", content: data.reply }]);
    } catch (err) {
      setChatMessages([...newMessages, { role: "assistant", content: `Error: ${err.message}` }]);
    }
    setChatLoading(false);
  };

  useEffect(() => { chatBottomRef.current?.scrollIntoView({ behavior: "smooth" }); }, [chatMessages]);

  return (
    <div className="latex-tab">
      <div className="latex-toolbar">
        <div className="latex-toolbar-left">
          <input value={filename} onChange={(e) => setFilename(e.target.value)} className="filename-input" placeholder="filename" />
          <span className="tex-ext">.tex</span>
          {files.length > 0 && (
            <select onChange={(e) => e.target.value && loadFile(e.target.value)} className="file-select" defaultValue="">
              <option value="" disabled>Open...</option>
              {files.map((f) => <option key={f} value={f}>{f}.tex</option>)}
            </select>
          )}
        </div>
        <div className="latex-toolbar-right">
          <button onClick={save} className="btn">Save</button>
          <button onClick={compile} disabled={compiling} className="btn btn-compile">{compiling ? "Compiling..." : "Build PDF"}</button>
          <button onClick={() => setShowChat(!showChat)} className={`btn ${showChat ? "btn-chat-active" : ""}`}>
            {showChat ? "Hide Chat" : "GPT Chat"}
          </button>
        </div>
      </div>
      {compileError && (
        <div className="error-banner">
          <span>COMPILE ERROR:</span><pre>{compileError}</pre>
          <button onClick={() => setCompileError(null)}>x</button>
        </div>
      )}

      {/* Selection tooltip */}
      {selectedText && !showChat && (
        <div className="selection-bar">
          <span className="selection-text">Selected: "{selectedText.slice(0, 60)}{selectedText.length > 60 ? "..." : ""}"</span>
          <button onClick={askAboutSelection} className="btn btn-ask">Ask GPT about this</button>
          <button onClick={() => setSelectedText("")} className="btn btn-dismiss">x</button>
        </div>
      )}

      <div className="latex-main">
        <div className="editor-pane">
          <Editor height="100%" defaultLanguage="latex" theme="vs-dark" value={tex} onChange={(v) => setTex(v || "")}
            options={{ fontSize: 14, fontFamily: "'JetBrains Mono', 'Cascadia Code', Consolas, monospace", minimap: { enabled: false }, wordWrap: "on", lineNumbers: "on", scrollBeyondLastLine: false, automaticLayout: true, tabSize: 2 }} />
        </div>

        <div className="preview-pane" ref={previewRef}>
          <div className="pane-label">Live Preview</div>
          <div className="paper-container">
            <Preview tex={tex} />
          </div>
        </div>

        {showChat && (
          <div className="latex-chat">
            <div className="latex-chat-header">
              <span>Paper Assistant</span>
              <div className="latex-chat-controls">
                <select value={chatModel} onChange={(e) => setChatModel(e.target.value)} className="model-select">
                  <option value="gpt-4o-mini">4o-mini</option>
                  <option value="gpt-4o">4o</option>
                  <option value="gpt-4.1">4.1</option>
                </select>
                <button onClick={() => setChatMessages([])} className="btn btn-sm">Clear</button>
              </div>
            </div>
            <div className="latex-chat-messages">
              {chatMessages.length === 0 && (
                <div className="latex-chat-hint">
                  Select text in the preview and click "Ask GPT about this", or type a question about your paper.
                </div>
              )}
              {chatMessages.map((m, i) => (
                <div key={i} className={`chat-msg ${m.role}`}>
                  <div className="msg-body">
                    <div className="msg-role">{m.role === "user" ? "YOU" : "GPT"}</div>
                    <div className="msg-content" dangerouslySetInnerHTML={{ __html: renderContent(m.content) }} />
                  </div>
                </div>
              ))}
              {chatLoading && <div className="chat-msg assistant"><div className="msg-body"><div className="msg-role">GPT</div><div className="msg-content typing">Thinking...</div></div></div>}
              <div ref={chatBottomRef} />
            </div>
            <div className="latex-chat-input">
              <textarea value={chatInput} onChange={(e) => setChatInput(e.target.value)}
                onKeyDown={(e) => { if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); sendChat(); } }}
                placeholder="Ask about your paper..." rows={2} />
              <button onClick={sendChat} disabled={chatLoading || !apiKey} className="send-btn">{chatLoading ? "..." : "Ask"}</button>
            </div>
          </div>
        )}
      </div>
      <div className="latex-status"><span>{tex.length} chars | {tex.split("\n").length} lines</span></div>
    </div>
  );
}

// ── Main App ────────────────────────────────────────────────────────────
export default function App() {
  const [tab, setTab] = useState("dashboard");
  const [tex, setTex] = useState("");
  const [filename, setFilename] = useState("paper");
  const [files, setFiles] = useState([]);
  const [apiKey, setApiKey] = useState(() => localStorage.getItem("openai-key") || "");
  const [claudeKey, setClaudeKey] = useState(() => localStorage.getItem("claude-key") || "");
  const [showKeyInput, setShowKeyInput] = useState(false);
  const [compiling, setCompiling] = useState(false);
  const [compileError, setCompileError] = useState(null);

  const loadFiles = useCallback(async () => {
    try { const res = await fetch(`${API}/files`); const data = await res.json(); setFiles(data.files || []); } catch { }
  }, []);

  const loadFile = async (name) => {
    try { const res = await fetch(`${API}/load/${name}`); const data = await res.json(); if (data.tex) { setTex(data.tex); setFilename(name); setTab("latex"); } } catch { }
  };

  const save = async () => {
    await fetch(`${API}/save`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ tex, filename }) });
    loadFiles();
  };

  const compile = async () => {
    setCompiling(true); setCompileError(null);
    try {
      const res = await fetch(`${API}/compile`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ tex, filename }) });
      if (res.ok) { window.open(URL.createObjectURL(await res.blob()), "_blank"); }
      else { const data = await res.json(); setCompileError(data.details || data.error); }
    } catch (err) { setCompileError(err.message); }
    setCompiling(false);
  };

  const saveOpenAIKey = (key) => { setApiKey(key); localStorage.setItem("openai-key", key); setShowKeyInput(false); };
  const saveClaudeKey = (key) => { setClaudeKey(key); localStorage.setItem("claude-key", key); };
  const newFile = () => { setTex(DEFAULT_TEX); setFilename("untitled"); setTab("latex"); };

  useEffect(() => { loadFiles(); }, [loadFiles]);
  useEffect(() => { loadFile("paper").catch(() => setTex(DEFAULT_TEX)); }, []);

  return (
    <div className="app">
      <nav className="sidebar">
        <div className="sidebar-brand"><div className="brand-icon">QFT</div></div>
        <div className="sidebar-tabs">
          <button className={`nav-tab ${tab === "dashboard" ? "active" : ""}`} onClick={() => setTab("dashboard")} title="Home">
            <span className="nav-icon">~</span><span className="nav-label">HOME</span>
          </button>
          <button className={`nav-tab ${tab === "latex" ? "active" : ""}`} onClick={() => setTab("latex")} title="Write Paper">
            <span className="nav-icon">W</span><span className="nav-label">WRITE</span>
          </button>
          <button className={`nav-tab ${tab === "projects" ? "active" : ""}`} onClick={() => setTab("projects")} title="Research">
            <span className="nav-icon">R</span><span className="nav-label">RESEARCH</span>
          </button>
          <button className={`nav-tab ${tab === "jarvis" ? "active" : ""}`} onClick={() => setTab("jarvis")} title="JARVIS Voice">
            <span className="nav-icon jarvis-nav-icon">J</span><span className="nav-label">JARVIS</span>
          </button>
        </div>
        <div className="sidebar-bottom">
          <button onClick={() => setShowKeyInput(!showKeyInput)} className={`nav-tab nav-key ${apiKey ? "has-key" : ""}`} title="API Keys">
            <span className="nav-icon">*</span><span className="nav-label">KEYS</span>
          </button>
        </div>
        {showKeyInput && (
          <div className="key-popup">
            <div className="key-popup-title">OPENAI API KEY</div>
            <input type="password" placeholder="sk-..." defaultValue={apiKey}
              onKeyDown={(e) => { if (e.key === "Enter") saveOpenAIKey(e.target.value); }} />
            <button onClick={(e) => saveOpenAIKey(e.target.previousSibling.value)}>CONNECT</button>
            <div className="key-popup-title" style={{ marginTop: 12 }}>ANTHROPIC API KEY</div>
            <input type="password" placeholder="sk-ant-..." defaultValue={claudeKey}
              onKeyDown={(e) => { if (e.key === "Enter") saveClaudeKey(e.target.value); }} />
            <button onClick={(e) => saveClaudeKey(e.target.previousSibling.value)} className="claude-connect-btn">CONNECT</button>
          </div>
        )}
      </nav>

      <main className="main-area">
        {tab === "dashboard" && <Dashboard files={files} onOpenFile={loadFile} onNewFile={newFile} onGoToTab={setTab} />}
        {tab === "latex" && <LatexTab tex={tex} setTex={setTex} filename={filename} setFilename={setFilename} files={files} loadFile={loadFile} save={save} compile={compile} compiling={compiling} compileError={compileError} setCompileError={setCompileError} apiKey={apiKey} />}
        {tab === "projects" && <ProjectsPage apiKey={apiKey} />}
        {tab === "jarvis" && <JarvisPage apiKey={apiKey} claudeKey={claudeKey} />}
      </main>
    </div>
  );
}
