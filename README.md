# ShapeHarness 🎯

🌎 **Language:** [English](README.md) | [Português (Brasil)](README.pt-BR.md)

**A lightweight, token-efficient AI Agent Harness for solo developers, powered by Shape Up and Vertical Slicing.**

Most AI development frameworks (like BMAD) are designed for multi-person teams, generating dozens of heavy markdown files that bloat your LLM's context window and burn tokens fast. **ShapeHarness** cuts the bureaucracy down to **2 core files** and **3 focused agent modes**, keeping solo developers and AI coding assistants locked onto shipping a working MVP fast.

---

## 🧠 Why ShapeHarness?

- **Zero Context Bloat:** Injects only the exact slice you are building right now—saving tokens and preventing AI hallucinations.
- **Shape Up Mindset:** Forces you to define an **Appetite** (fixed time budget) and strict **No-Gos** before writing a single line of code.
- **Vertical Slicing:** Builds end-to-end working features (Database + Logic + UI) one slice at a time instead of disconnected layers.
- **Zero Dependencies:** Pure Python CLI (`stdlib` only). Works seamlessly with Antigravity, Cursor, Windsurf, VS Code, or any LLM chat.

---

## 🚀 Installation

Install directly from GitHub via `pip` or `pipx`:

```bash
pip install git+https://github.com/Andre2kLuiz/ShapeHarness.git
```

*(Or clone the repository and run `pip install -e .` for local development).*

---

## 🛠️ Workflow (3 Simple Steps)

### 1. Initialize your project
Navigate to your project folder and run:
```bash
shape init
```
This creates a `.solo/` directory with `PITCH.md`, `SLICES.md`, and `AGENTS.md`.

### 2. Shape & Slice your MVP
Generate the prompt for the **Shaper** agent to cut scope and define your Pitch:
```bash
shape prompt shaper
```
Once `PITCH.md` is ready, break it into 3–5 end-to-end vertical slices:
```bash
shape prompt slicer
```

### 3. Build one slice at a time (Clean Context)
Open a fresh chat in your AI IDE and generate the focused prompt for the current slice:
```bash
shape prompt builder --slice 1
```
Test the working slice, mark `[x]` in `.solo/SLICES.md`, commit your code, and check your progress anytime with:
```bash
shape status
```

---

## 📄 License

MIT
