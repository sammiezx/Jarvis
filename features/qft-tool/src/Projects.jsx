import { useState, useEffect, useRef } from "react";
import "katex/dist/katex.min.css";
import katex from "katex";

const API = "http://localhost:3003/api";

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
  html = html.replace(/\*\*(.*?)\*\*/g, "<b>$1</b>");
  html = html.replace(/\n/g, "<br>");
  return html;
}

// ── Project List View ──────────────────────────────────────────────────
function ProjectList({ projects, onOpen, onCreate, onDelete }) {
  const [showNew, setShowNew] = useState(false);
  const [newName, setNewName] = useState("");
  const [newDesc, setNewDesc] = useState("");
  const [newTags, setNewTags] = useState("");

  const handleCreate = () => {
    if (!newName.trim()) return;
    onCreate({ name: newName, description: newDesc, tags: newTags.split(",").map(t => t.trim()).filter(Boolean) });
    setNewName(""); setNewDesc(""); setNewTags(""); setShowNew(false);
  };

  return (
    <div className="proj-list">
      <div className="proj-list-header">
        <h2>Research Projects</h2>
        <button onClick={() => setShowNew(!showNew)} className="btn btn-compile">
          {showNew ? "Cancel" : "New Project"}
        </button>
      </div>

      {showNew && (
        <div className="proj-new-form">
          <input value={newName} onChange={(e) => setNewName(e.target.value)} placeholder="Project name (e.g., Extending Hawking Radiation)" className="proj-input" />
          <textarea value={newDesc} onChange={(e) => setNewDesc(e.target.value)} placeholder="Description — what are you investigating?" className="proj-textarea" rows={3} />
          <input value={newTags} onChange={(e) => setNewTags(e.target.value)} placeholder="Tags (comma separated): QFT, black holes, Hawking" className="proj-input" />
          <button onClick={handleCreate} className="btn btn-compile">Create Project</button>
        </div>
      )}

      {projects.length === 0 && !showNew && (
        <div className="proj-empty">
          <h3>No projects yet</h3>
          <p>Create a research project to organize your papers, notes, and ideas around a specific topic.</p>
        </div>
      )}

      <div className="proj-grid">
        {projects.map((p) => (
          <div key={p.slug} className="proj-card" onClick={() => onOpen(p.slug)}>
            <div className="proj-card-status">{p.status === "active" ? "Active" : "Archived"}</div>
            <h3>{p.name}</h3>
            <p>{p.description}</p>
            {p.tags?.length > 0 && (
              <div className="proj-tags">
                {p.tags.map((t, i) => <span key={i} className="proj-tag">{t}</span>)}
              </div>
            )}
            <div className="proj-card-meta">
              Created {new Date(p.created).toLocaleDateString()}
            </div>
            <button className="proj-card-del" onClick={(e) => { e.stopPropagation(); onDelete(p.slug); }}>Delete</button>
          </div>
        ))}
      </div>
    </div>
  );
}

// ── Project Detail View ────────────────────────────────────────────────
function ProjectDetail({ slug, apiKey, onBack }) {
  const [project, setProject] = useState(null);
  const [files, setFiles] = useState({ papers: [], notes: [], materials: [] });
  const [activeView, setActiveView] = useState("overview"); // overview, papers, notes, chat, arxiv
  const [chatMessages, setChatMessages] = useState([]);
  const [chatInput, setChatInput] = useState("");
  const [chatLoading, setChatLoading] = useState(false);
  const [chatModel, setChatModel] = useState("gpt-4o-mini");
  const [arxivQuery, setArxivQuery] = useState("");
  const [arxivResults, setArxivResults] = useState([]);
  const [arxivLoading, setArxivLoading] = useState(false);
  const [adding, setAdding] = useState("");
  const [newQuestion, setNewQuestion] = useState("");
  const [newInsight, setNewInsight] = useState("");
  const [editingNote, setEditingNote] = useState(null);
  const [noteTitle, setNoteTitle] = useState("");
  const [noteContent, setNoteContent] = useState("");
  const [viewingPdf, setViewingPdf] = useState(null);
  const fileInputRef = useRef();
  const chatBottomRef = useRef();

  const loadProject = async () => {
    try {
      const res = await fetch(`${API}/projects/${slug}`);
      const data = await res.json();
      setProject(data);
    } catch {}
  };

  const loadFiles = async () => {
    try {
      const res = await fetch(`${API}/projects/${slug}/files`);
      const data = await res.json();
      setFiles(data);
    } catch {}
  };

  useEffect(() => { loadProject(); loadFiles(); }, [slug]);

  const updateProject = async (updates) => {
    await fetch(`${API}/projects/${slug}`, {
      method: "PUT",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(updates),
    });
    loadProject();
  };

  const uploadFile = async (e, type) => {
    const file = e.target.files[0];
    if (!file) return;
    const form = new FormData();
    form.append("file", file);
    form.append("type", type);
    await fetch(`${API}/projects/${slug}/upload`, { method: "POST", body: form });
    loadFiles();
    e.target.value = "";
  };

  const deleteFile = async (path) => {
    await fetch(`${API}/projects/${slug}/file/${encodeURIComponent(path)}`, { method: "DELETE" });
    loadFiles();
  };

  const saveNote = async () => {
    if (!noteTitle.trim()) return;
    await fetch(`${API}/projects/${slug}/note`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ title: noteTitle, content: noteContent }),
    });
    setEditingNote(null); setNoteTitle(""); setNoteContent("");
    loadFiles();
  };

  const openNote = async (title) => {
    const res = await fetch(`${API}/projects/${slug}/note/${encodeURIComponent(title)}`);
    const data = await res.json();
    setNoteTitle(title.replace(".md", ""));
    setNoteContent(data.content || "");
    setEditingNote(title);
  };

  const addQuestion = () => {
    if (!newQuestion.trim() || !project) return;
    updateProject({ open_questions: [...(project.open_questions || []), newQuestion] });
    setNewQuestion("");
  };

  const removeQuestion = (idx) => {
    if (!project) return;
    updateProject({ open_questions: project.open_questions.filter((_, i) => i !== idx) });
  };

  const addInsight = () => {
    if (!newInsight.trim() || !project) return;
    updateProject({ key_insights: [...(project.key_insights || []), newInsight] });
    setNewInsight("");
  };

  const removeInsight = (idx) => {
    if (!project) return;
    updateProject({ key_insights: project.key_insights.filter((_, i) => i !== idx) });
  };

  // Chat
  const sendChat = async () => {
    if (!chatInput.trim() || !apiKey) return;
    const userMsg = { role: "user", content: chatInput };
    const newMsgs = [...chatMessages, userMsg];
    setChatMessages(newMsgs);
    setChatInput("");
    setChatLoading(true);
    try {
      const res = await fetch(`${API}/projects/${slug}/chat`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ messages: newMsgs, apiKey, model: chatModel, engine: "openai" }),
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

  // Arxiv search
  const searchArxiv = async () => {
    if (!arxivQuery.trim()) return;
    setArxivLoading(true);
    try {
      const res = await fetch(`${API}/projects/${slug}/arxiv-search`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ query: arxivQuery, max_results: 8 }),
      });
      const data = await res.json();
      setArxivResults(data.results || []);
    } catch {}
    setArxivLoading(false);
  };

  const addFromArxiv = async (arxivId) => {
    setAdding(arxivId);
    try {
      await fetch(`${API}/projects/${slug}/arxiv-add`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ arxiv_id: arxivId }),
      });
      loadFiles();
    } catch {}
    setAdding("");
  };

  if (!project) return <div className="proj-loading">Loading project...</div>;

  return (
    <div className="proj-detail">
      {/* Header */}
      <div className="proj-detail-header">
        <div className="proj-detail-left">
          <button onClick={onBack} className="btn btn-sm">Back</button>
          <h2>{project.name}</h2>
        </div>
        <div className="proj-detail-nav">
          {["overview", "papers", "notes", "chat", "arxiv"].map((v) => (
            <button key={v} className={`proj-nav-btn ${activeView === v ? "active" : ""}`} onClick={() => setActiveView(v)}>
              {v.charAt(0).toUpperCase() + v.slice(1)}
            </button>
          ))}
        </div>
      </div>

      {/* Hidden file input (always rendered) */}
      <input ref={fileInputRef} type="file" accept=".pdf,.png,.jpg,.jpeg,.txt,.tex,.md" onChange={(e) => uploadFile(e, "paper")} style={{ display: "none" }} />

      {/* PDF Viewer Overlay */}
      {viewingPdf && (
        <div className="proj-pdf-overlay">
          <div className="proj-pdf-bar">
            <span>{viewingPdf}</span>
            <button onClick={() => setViewingPdf(null)} className="btn btn-sm">Close</button>
          </div>
          <iframe src={`${API}/projects/${slug}/file/${encodeURIComponent(viewingPdf)}`} className="proj-pdf-frame" title="PDF" />
        </div>
      )}

      <div className="proj-detail-body">
        {/* ── Overview ──────────────────────────────────────────────── */}
        {activeView === "overview" && (
          <div className="proj-overview">
            <div className="proj-overview-grid">
              <div className="proj-section">
                <h3>About</h3>
                <p className="proj-desc">{project.description || "No description yet."}</p>
                {project.tags?.length > 0 && (
                  <div className="proj-tags">{project.tags.map((t, i) => <span key={i} className="proj-tag">{t}</span>)}</div>
                )}
                <div className="proj-stats">
                  <span>{files.papers?.length || 0} papers</span>
                  <span>{files.notes?.length || 0} notes</span>
                  <span>{files.materials?.length || 0} materials</span>
                </div>
              </div>

              <div className="proj-section">
                <h3>Open Questions</h3>
                <div className="proj-items">
                  {(project.open_questions || []).map((q, i) => (
                    <div key={i} className="proj-item question">
                      <span>? {q}</span>
                      <button onClick={() => removeQuestion(i)} className="proj-item-del">x</button>
                    </div>
                  ))}
                </div>
                <div className="proj-add-row">
                  <input value={newQuestion} onChange={(e) => setNewQuestion(e.target.value)}
                    onKeyDown={(e) => e.key === "Enter" && addQuestion()}
                    placeholder="Add a question..." className="proj-input-sm" />
                  <button onClick={addQuestion} className="btn btn-sm">Add</button>
                </div>
              </div>

              <div className="proj-section">
                <h3>Key Insights</h3>
                <div className="proj-items">
                  {(project.key_insights || []).map((ins, i) => (
                    <div key={i} className="proj-item insight">
                      <span>{ins}</span>
                      <button onClick={() => removeInsight(i)} className="proj-item-del">x</button>
                    </div>
                  ))}
                </div>
                <div className="proj-add-row">
                  <input value={newInsight} onChange={(e) => setNewInsight(e.target.value)}
                    onKeyDown={(e) => e.key === "Enter" && addInsight()}
                    placeholder="Add an insight..." className="proj-input-sm" />
                  <button onClick={addInsight} className="btn btn-sm">Add</button>
                </div>
              </div>
            </div>
          </div>
        )}

        {/* ── Papers ────────────────────────────────────────────────── */}
        {activeView === "papers" && (
          <div className="proj-papers">
            <div className="proj-section-header">
              <h3>Papers & PDFs</h3>
              <button onClick={() => fileInputRef.current?.click()} className="btn btn-compile">Upload PDF</button>
            </div>
            <div className="proj-file-list">
              {(files.papers || []).length === 0 && <p className="proj-empty-hint">No papers yet. Upload a PDF or add from arXiv.</p>}
              {(files.papers || []).map((f, i) => (
                <div key={i} className="proj-file-item">
                  <div className="proj-file-icon">PDF</div>
                  <span className="proj-file-name" onClick={() => setViewingPdf(`papers/${f}`)}>{f}</span>
                  <button onClick={() => deleteFile(`papers/${f}`)} className="proj-item-del">x</button>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* ── Notes ─────────────────────────────────────────────────── */}
        {activeView === "notes" && (
          <div className="proj-notes">
            <div className="proj-section-header">
              <h3>Research Notes</h3>
              <button onClick={() => { setEditingNote("new"); setNoteTitle(""); setNoteContent(""); }} className="btn btn-compile">New Note</button>
            </div>

            {editingNote ? (
              <div className="proj-note-editor">
                <input value={noteTitle} onChange={(e) => setNoteTitle(e.target.value)} placeholder="Note title" className="proj-input" />
                <textarea value={noteContent} onChange={(e) => setNoteContent(e.target.value)} placeholder="Write your notes in markdown..." className="proj-note-textarea" rows={15} />
                <div className="proj-note-actions">
                  <button onClick={saveNote} className="btn btn-compile">Save</button>
                  <button onClick={() => setEditingNote(null)} className="btn">Cancel</button>
                </div>
              </div>
            ) : (
              <div className="proj-file-list">
                {(files.notes || []).length === 0 && <p className="proj-empty-hint">No notes yet. Start writing your research notes.</p>}
                {(files.notes || []).map((f, i) => (
                  <div key={i} className="proj-file-item" onClick={() => openNote(f)}>
                    <div className="proj-file-icon note-icon">MD</div>
                    <span className="proj-file-name">{f.replace(".md", "")}</span>
                    <button onClick={(e) => { e.stopPropagation(); deleteFile(`notes/${f}`); }} className="proj-item-del">x</button>
                  </div>
                ))}
              </div>
            )}
          </div>
        )}

        {/* ── Chat ──────────────────────────────────────────────────── */}
        {activeView === "chat" && (
          <div className="proj-chat">
            <div className="proj-chat-context">
              Chatting about: <b>{project.name}</b> — AI sees all your papers, notes, questions, and insights.
              <select value={chatModel} onChange={(e) => setChatModel(e.target.value)} className="model-select" style={{ marginLeft: 12 }}>
                <option value="gpt-4o-mini">4o-mini (fast)</option>
                <option value="gpt-4o">4o</option>
                <option value="gpt-4.1">4.1</option>
              </select>
            </div>
            <div className="proj-chat-messages">
              {chatMessages.length === 0 && (
                <div className="proj-chat-hint">
                  Ask questions about your research. The AI has context from all your papers, notes, open questions, and insights in this project.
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
              {chatLoading && <div className="chat-msg assistant"><div className="msg-avatar">AI</div><div className="msg-body"><div className="msg-role">AI</div><div className="msg-content typing">Analyzing your research...</div></div></div>}
              <div ref={chatBottomRef} />
            </div>
            <div className="proj-chat-input">
              <textarea value={chatInput} onChange={(e) => setChatInput(e.target.value)}
                onKeyDown={(e) => { if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); sendChat(); } }}
                placeholder="Ask about your research..." rows={2} />
              <button onClick={sendChat} disabled={chatLoading || !apiKey} className="send-btn">{chatLoading ? "..." : "Ask"}</button>
            </div>
          </div>
        )}

        {/* ── arXiv Search ──────────────────────────────────────────── */}
        {activeView === "arxiv" && (
          <div className="proj-arxiv">
            <div className="proj-arxiv-search">
              <input value={arxivQuery} onChange={(e) => setArxivQuery(e.target.value)}
                onKeyDown={(e) => e.key === "Enter" && searchArxiv()}
                placeholder="Search arXiv (e.g., Hawking radiation semiclassical, Bogoliubov black hole)" className="proj-input" />
              <button onClick={searchArxiv} disabled={arxivLoading} className="btn btn-compile">
                {arxivLoading ? "Searching..." : "Search arXiv"}
              </button>
            </div>
            <div className="proj-arxiv-results">
              {arxivResults.length === 0 && !arxivLoading && (
                <p className="proj-empty-hint">Search arXiv for papers related to your research. You can add them directly to your project.</p>
              )}
              {arxivResults.map((r, i) => (
                <div key={i} className="proj-arxiv-card">
                  <h4>{r.title}</h4>
                  <div className="proj-arxiv-authors">{r.authors}</div>
                  <p className="proj-arxiv-abstract">{r.abstract?.slice(0, 300)}{r.abstract?.length > 300 ? "..." : ""}</p>
                  <div className="proj-arxiv-actions">
                    <span className="proj-arxiv-id">{r.arxiv_id}</span>
                    <a href={r.pdf_url} target="_blank" rel="noreferrer" className="btn btn-sm">View PDF</a>
                    <button onClick={() => addFromArxiv(r.arxiv_id)} disabled={adding === r.arxiv_id} className="btn btn-compile btn-sm">
                      {adding === r.arxiv_id ? "Adding..." : "Add to Project"}
                    </button>
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}

// ── Main Projects Page ──────────────────────────────────────────────────
export default function ProjectsPage({ apiKey }) {
  const [projects, setProjects] = useState([]);
  const [activeSlug, setActiveSlug] = useState(null);

  const loadProjects = async () => {
    try {
      const res = await fetch(`${API}/projects`);
      const data = await res.json();
      setProjects(data.projects || []);
    } catch {}
  };

  useEffect(() => { loadProjects(); }, []);

  const createProject = async (data) => {
    await fetch(`${API}/projects`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(data),
    });
    loadProjects();
  };

  const deleteProject = async (slug) => {
    if (!confirm(`Delete project "${slug}"?`)) return;
    await fetch(`${API}/projects/${slug}`, { method: "DELETE" });
    if (activeSlug === slug) setActiveSlug(null);
    loadProjects();
  };

  if (activeSlug) {
    return <ProjectDetail slug={activeSlug} apiKey={apiKey} onBack={() => { setActiveSlug(null); loadProjects(); }} />;
  }

  return <ProjectList projects={projects} onOpen={setActiveSlug} onCreate={createProject} onDelete={deleteProject} />;
}
