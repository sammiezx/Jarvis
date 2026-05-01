import express from "express";
import cors from "cors";
import { writeFileSync, readFileSync, existsSync, readdirSync } from "fs";
import { execSync } from "child_process";
import { join, resolve } from "path";
import OpenAI from "openai";

const app = express();
app.use(cors());
app.use(express.json({ limit: "5mb" }));

const WORK_DIR = resolve("..", "papers");
if (!existsSync(WORK_DIR)) {
  execSync(`mkdir -p "${WORK_DIR}"`);
}

// ── Compile LaTeX ───────────────────────────────────────────────────────
app.post("/api/compile", (req, res) => {
  const { tex, filename = "paper" } = req.body;
  if (!tex) return res.status(400).json({ error: "No tex content" });

  const texPath = join(WORK_DIR, `${filename}.tex`);
  const pdfPath = join(WORK_DIR, `${filename}.pdf`);

  try {
    writeFileSync(texPath, tex, "utf-8");

    const PDFLATEX =
      "C:/Users/LENOVO/AppData/Local/Programs/MiKTeX/miktex/bin/x64/pdflatex.exe";

    // Run twice for references
    for (let i = 0; i < 2; i++) {
      execSync(
        `"${PDFLATEX}" -interaction=nonstopmode -output-directory="${WORK_DIR}" "${texPath}"`,
        { timeout: 60000, stdio: "pipe" }
      );
    }

    if (existsSync(pdfPath)) {
      const pdf = readFileSync(pdfPath);
      res.setHeader("Content-Type", "application/pdf");
      res.send(pdf);
    } else {
      res.status(500).json({ error: "PDF not generated" });
    }
  } catch (err) {
    // Try to extract useful error from log
    const logPath = join(WORK_DIR, `${filename}.log`);
    let logSnippet = "";
    if (existsSync(logPath)) {
      const log = readFileSync(logPath, "utf-8");
      const lines = log.split("\n");
      const errorLines = lines.filter(
        (l) => l.startsWith("!") || l.includes("Error")
      );
      logSnippet = errorLines.slice(0, 10).join("\n");
    }
    res.status(500).json({
      error: "Compilation failed",
      details: logSnippet || err.message,
    });
  }
});

// ── Save / Load files ───────────────────────────────────────────────────
app.post("/api/save", (req, res) => {
  const { tex, filename = "paper" } = req.body;
  const texPath = join(WORK_DIR, `${filename}.tex`);
  writeFileSync(texPath, tex, "utf-8");
  res.json({ ok: true, path: texPath });
});

app.get("/api/load/:filename", (req, res) => {
  const texPath = join(WORK_DIR, `${req.params.filename}.tex`);
  if (!existsSync(texPath)) return res.status(404).json({ error: "Not found" });
  res.json({ tex: readFileSync(texPath, "utf-8") });
});

app.get("/api/files", (_req, res) => {
  const files = readdirSync(WORK_DIR)
    .filter((f) => f.endsWith(".tex"))
    .map((f) => f.replace(".tex", ""));
  res.json({ files });
});

// ── GPT Chat ────────────────────────────────────────────────────────────
app.post("/api/chat", async (req, res) => {
  const { messages, apiKey, model = "gpt-4o" } = req.body;
  if (!apiKey) return res.status(400).json({ error: "No API key" });
  if (!messages) return res.status(400).json({ error: "No messages" });

  try {
    const openai = new OpenAI({ apiKey });

    const systemMsg = {
      role: "system",
      content: `You are a brilliant theoretical physics research assistant, specializing in quantum field theory, general relativity, and mathematical physics. You help the user write, debug, and improve LaTeX papers. When writing equations, always use proper LaTeX notation. Be precise, rigorous, and concise. If the user shares LaTeX code, you can suggest improvements, fix errors, or extend the content.`,
    };

    const completion = await openai.chat.completions.create({
      model,
      messages: [systemMsg, ...messages],
      temperature: 0.7,
      max_tokens: 4096,
    });

    res.json({ reply: completion.choices[0].message.content });
  } catch (err) {
    res.status(500).json({ error: err.message });
  }
});

const PORT = 3003;
app.listen(PORT, () => console.log(`Server running on http://localhost:${PORT}`));
