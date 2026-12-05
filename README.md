# ShapeHarness 🎯

🌎 **Language:** [English](README.md) | [Português (Brasil)](README.pt-BR.md)

**A lightweight, token-efficient AI Agent Harness for solo developers, powered by Shape Up and Vertical Slicing.**

Most AI development frameworks (like BMAD) are designed for multi-person teams, generating dozens of heavy markdown files that bloat your LLM's context window and burn tokens fast. **ShapeHarness** cuts the bureaucracy down to **2 core files** and **3 focused agent modes**, keeping solo developers and AI coding assistants locked onto shipping a working MVP fast.

---

## 🧠 Why ShapeHarness?

- **Zero Context Bloat:** Injects only the exact slice you are building right now—saving tokens and preventing AI hallucinations.
- **Shape Up Mindset:** Forces you to define an **Appetite** (fixed time budget) and strict **No-Gos** before writing a single line of code.
- **Vertical Slicing:** Builds end-to-end working features (Database + Logic + UI) one slice at a time instead of disconnected layers.
- **Auto-Clipboard & Zero Dependencies:** Pure Python CLI (`stdlib` only) that automatically copies prompts to your clipboard. Works seamlessly with Antigravity, Cursor, Windsurf, VS Code, or any LLM chat.

---

## 🚀 Installation

Install directly from GitHub via `pip` or `pipx`:

```bash
pip install git+https://github.com
```

*(Or clone the repository and run `pip install -e .` for local development. On Linux, `xclip`, `xsel`, or `wl-copy` enables automatic clipboard copy).*

---

## 🛠️ Workflow (3 Simple Steps)

### 1. Initialize your project
Navigate to your project folder and run:
```bash
shape init
```
This creates a `.solo/` directory with `PITCH.md`, `SLICES.md`, and `AGENTS.md`.

### 2. Shape & Slice your MVP
Generate and auto-copy the prompt for the **Shaper** agent to cut scope and define your Pitch:
```bash
shape prompt shaper
```
Once `PITCH.md` is ready, break it into 3–5 end-to-end vertical slices:
```bash
shape prompt slicer
```

### 3. Build one slice at a time (Clean Context)
Open a fresh chat in your AI IDE, generate the focused prompt for the current slice (already copied to your `Ctrl+V`), and paste it:
```bash
shape prompt builder --slice 1
```
Test the working slice, mark `[x]` in `.solo/SLICES.md`, commit your code, and check your progress anytime with:
```bash
shape status
```

### Extra CLI Options
- `shape prompt <agent> --no-copy`: Prints the prompt to the terminal without copying it to the clipboard.
- `shape --version`: Displays the installed version (`ShapeHarness 0.2.0`).

---

## 📄 License

MIT
