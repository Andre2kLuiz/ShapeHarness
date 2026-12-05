# ShapeHarness 🎯

🌎 **Language:** [English](README.md) | [Português (Brasil)](README.pt-BR.md)

**A lightweight, token-efficient AI Agent Harness for solo developers, powered by Shape Up and Vertical Slicing.**

Most AI development frameworks (like BMAD) are designed for multi-person teams, generating dozens of heavy markdown files that bloat your LLM's context window and burn tokens fast. **ShapeHarness** cuts the bureaucracy down to **2 core files** and **4 focused agent modes**, keeping solo developers and AI coding assistants locked onto shipping a working MVP fast.

---

## 🧠 Why ShapeHarness?

- **Zero Context Bloat:** Injects only the exact slice you are building right now—saving tokens and preventing AI hallucinations.
- **Shape Up Mindset:** Forces you to define an **Appetite** (fixed time budget) and strict **No-Gos** before writing a single line of code.
- **Vertical Slicing:** Builds end-to-end working features (Database + Logic + UI) one slice at a time instead of disconnected layers.
- **IDE Slash Commands & Auto-Clipboard:** Pure Python CLI (`stdlib` only) that automatically copies prompts to your clipboard and integrates `/help`, `/shaper`, `/slicer`, `/builder`, `/review`, and `/status` directly into your AI IDE chat.

---

## 🚀 Installation

### Recommended (Global CLI via `pipx` — avoids Linux PEP 668 issues)
```bash
pipx install git+https://github.com/Andre2kLuiz/ShapeHarness
```

### Or inside a Virtual Environment (`.venv`)
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install git+https://github.com/Andre2kLuiz/ShapeHarness
```

*(For local development, clone the repository and run `pip install -e .`. On Linux, having `xclip`, `xsel`, or `wl-copy` installed enables automatic clipboard copy).*

---

## 🛠️ Workflow

### 1. Initialize your project
Navigate to your project folder and run:
```bash
shape init
```
This creates a `.solo/` directory (`PITCH.md`, `SLICES.md`, `AGENTS.md`) and IDE rule hooks (`.cursorrules`, `.windsurfrules`).

- Inside a Git repository, `.solo/` is created at the **repository root**, even if you run the command from a subfolder.
- Outside a Git repository, it is created in the current directory.
- If you already have `.cursorrules` or `.windsurfrules`, ShapeHarness **appends** its rules inside a marked block and leaves your existing content untouched.

### 2. Shape & Slice your MVP
Generate and auto-copy the prompt for the **Shaper** agent (or type `/shaper` in your AI chat) to cut scope and define your Pitch:
```bash
shape prompt shaper
```
Once `PITCH.md` is ready, break it into 3–5 end-to-end vertical slices (or type `/slicer`):
```bash
shape prompt slicer
```

### 3. Build one slice at a time (Clean Context)
Open a fresh chat in your AI IDE and automatically grab the prompt for the **next pending slice** (already copied to your `Ctrl+V`):
```bash
shape prompt next
```
*(Or specify a slice manually with `shape prompt builder --slice 1` or `/builder 1` in chat. Slice numbers outside the valid range are rejected with a message showing the valid range.)*

Once tested and working, mark the slice as done and check your progress:
```bash
shape done 1
shape status
```

### 4. Review & Start the Next Cycle (V2, V3...)
Before shipping, run a focused code review:
```bash
shape prompt review
```
Ready to build V2? Archive the current cycle and start fresh:
```bash
shape cycle v1
```
`shape cycle` asks for confirmation before moving files. Use `shape cycle v1 --yes` to skip the prompt. Cycle names may contain only letters, numbers, `.`, `_` and `-`, and must start with a letter or number.

### 5. Update IDE rules
If you installed a newer version of ShapeHarness, refresh the rules in `.cursorrules` and `.windsurfrules`:
```bash
shape hooks
```
Only the ShapeHarness block is replaced; the rest of your files is preserved.

---

## 📋 Command Reference

| Terminal CLI | AI Chat Slash Command | Description |
| :--- | :--- | :--- |
| `shape init` | — | Initializes `.solo/` templates and IDE hooks (at the Git root, if any) |
| `shape help` | `/help` | Shows the full workflow and command guide |
| `shape prompt shaper` | `/shaper` | Cuts scope and fills `PITCH.md` |
| `shape prompt slicer` | `/slicer` | Breaks `PITCH.md` into vertical slices |
| `shape prompt next` | `/builder [N]` | Builds the next pending slice (or slice N) |
| `shape prompt review` | `/review` | Reviews code for bugs and scope creep |
| `shape done <N>` | — | Marks slice `<N>` as completed `[x]` |
| `shape status` | `/status` | Displays current cycle progress |
| `shape cycle <name>` | — | Archives current cycle and resets for V2+ (asks for confirmation; `--yes` skips it) |
| `shape hooks` | — | Updates the rules in `.cursorrules` and `.windsurfrules` |
| `shape --version` | — | Shows installed version (`ShapeHarness 0.3.0`) |

*(Add `--no-copy` to any `shape prompt` command to print without copying to clipboard).*

### Running commands from subfolders

Commands such as `status`, `done`, `prompt`, `cycle`, and `hooks` search upward from the current directory until they find `.solo/`. The search stops at the root of the Git repository, so a `.solo/` from another project is never used by mistake. If no `.solo/` is found, the command tells you to run `shape init`.

---

## 📄 License

MIT