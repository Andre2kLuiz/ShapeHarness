# ShapeHarness 🎯

![ShapeHarness demo](docs/demo.gif)

🌎 **Language:** [English](README.md) | [Português (Brasil)](README.pt-BR.md)

**A lightweight, token-efficient AI Agent Harness for solo developers, powered by Shape Up and Vertical Slicing.**

Most AI development frameworks (like BMAD) are designed for multi-person teams, generating dozens of heavy markdown files that bloat your LLM's context window and burn tokens fast. **ShapeHarness** cuts the bureaucracy down to **3 core files** and **4 focused agent modes**, keeping solo developers and AI coding assistants locked onto shipping a working MVP fast.

---

## 🧠 Why ShapeHarness?

- **Zero Context Bloat:** Injects only the exact slice you are building right now, saving tokens and preventing AI hallucinations.
- **Shape Up Mindset:** Forces you to define an **Appetite** (fixed time budget), **Rabbit Holes** (risks that could consume that budget) and strict **No-Gos** before writing a single line of code.
- **Vertical Slicing:** Builds end-to-end working features (Database + Logic + UI) one slice at a time instead of disconnected layers.
- **Circuit Breaker:** If a slice runs past its appetite, the agent stops and goes back to shaping instead of extending the deadline.
- **IDE Slash Commands & Auto-Clipboard:** Pure Python CLI (`stdlib` only) that automatically copies prompts to your clipboard and integrates `/help`, `/shaper`, `/slicer`, `/builder`, `/review`, and `/status` directly into your AI IDE chat.

---

## 📚 Methodology

ShapeHarness is an adaptation of the **Shape Up** method, created by Ryan Singer at Basecamp and published for free at [basecamp.com/shapeup](https://basecamp.com/shapeup). Read it to understand the reasoning behind the workflow. The main ideas used here are:

- **Appetite vs. estimate:** you start from a time budget and shape the solution to fit it.
- **Fixed time, variable scope:** the deadline is fixed; scope is what gets cut.
- **Pitch:** problem, appetite, solution, rabbit holes and no-gos, written before building.
- **Integrate one slice:** build a feature end to end before expanding, so there is something real to test.
- **Circuit breaker:** a project that exceeds its appetite is reshaped, not extended.
- **Done means deployed:** a slice counts as done only when it works in the real flow.

The book was written for product teams. ShapeHarness applies these ideas to a solo developer working with an AI assistant. For larger teams, use the original method.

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

To install a specific version, add the tag at the end, for example `@v0.5.3`.

*(For local development, clone the repository and run `pip install -e .`. On Linux, having `xclip`, `xsel`, or `wl-copy` installed enables automatic clipboard copy).*

---

## 🛠️ Workflow

New here? Follow the step-by-step guide in [docs/TUTORIAL.md](docs/TUTORIAL.en.md).

### 1. Initialize your project
Navigate to your project folder and run:
```bash
shape init
```
This creates a `.solo/` directory (`PITCH.md`, `SLICES.md`, `AGENTS.md`) and IDE rule hooks (`.cursorrules`, `.windsurfrules`, `CLAUDE.md`, `AGENTS.md`).

- Inside a Git repository, `.solo/` is created at the **repository root**, even if you run the command from a subfolder.
- Outside a Git repository, it is created in the current directory.
- If you already have `.cursorrules` or `.windsurfrules`, ShapeHarness **appends** its rules inside a marked block and leaves your existing content untouched.

### 2. Shape & Slice your MVP
Generate and auto-copy the prompt for the **Shaper** agent (or type `/shaper` in your AI chat) to cut scope and define your Pitch:
```bash
shape prompt shaper
```
The Pitch includes the appetite, the happy path, **rabbit holes** (risks to check before building) and the no-gos.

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

If the slice doesn't fit the appetite, the Builder cuts details from the slice and records what was left out. It does not extend the deadline. If the appetite is exceeded, the circuit breaker sends you back to the Shaper (`/shaper`) to reshape the problem.

A slice is done when it works end to end in the real flow and has been tested manually. Then mark it and check your progress:
```bash
shape done 1
shape status
```

### 4. Review & Start the Next Cycle (V2, V3...)
Before shipping, run a focused code review. The Reviewer looks at edge cases: invalid input, empty states, limit values and validation failures.
```bash
shape prompt review
```
Ready to build V2? Archive the current cycle and start fresh:
```bash
shape cycle v1
```
`shape cycle` asks for confirmation before moving files. Use `shape cycle v1 --yes` to skip the prompt. Cycle names may contain only letters, numbers, `.`, `_` and `-`, and must start with a letter or number.

### 5. Update IDE rules
If you installed a newer version of ShapeHarness, refresh the rules in `.cursorrules`, `.windsurfrules`, `CLAUDE.md`, `AGENTS.md`:
```bash
shape hooks
```
Only the ShapeHarness block is replaced; the rest of your files is preserved.

> **Note:** templates are copied on `shape init` and `shape cycle`. Projects created with older versions keep their existing `PITCH.md`, `SLICES.md` and `AGENTS.md`. To use the new sections (rabbit holes, definition of done, circuit breaker), edit those files by hand or start a new cycle.

---

## 📋 Command Reference

| Terminal CLI | AI Chat Slash Command | Description |
| :--- | :--- | :--- |
| `shape init` | — | Initializes `.solo/` templates and IDE hooks (at the Git root, if any) |
| `shape help` | `/help` | Shows the full workflow and command guide |
| `shape prompt shaper` | `/shaper` | Cuts scope and fills `PITCH.md` (appetite, rabbit holes, no-gos) |
| `shape prompt slicer` | `/slicer` | Breaks `PITCH.md` into vertical slices |
| `shape prompt next` | `/builder [N]` | Builds the next pending slice (or slice N) |
| `shape prompt review` | `/review` | Reviews edge cases, bugs and scope creep |
| `shape done <N>` | — | Marks slice `<N>` as completed `[x]` |
| `shape status` | `/status` | Displays current cycle progress |
| `shape tutorial` | — | Shows the next step, based on the project state |
| `shape cycle <name>` | — | Archives current cycle and resets for V2+ (asks for confirmation; `--yes` skips it) |
| `shape hooks` | — | Updates the rules in `.cursorrules`, `.windsurfrules`, `CLAUDE.md`, `AGENTS.md` |
| `shape --version` | — | Shows installed version (`ShapeHarness 0.5.11`) |

*(Add `--no-copy` to any `shape prompt` command to print without copying to clipboard).*

### Running commands from subfolders

Commands such as `status`, `done`, `prompt`, `cycle`, and `hooks` search upward from the current directory until they find `.solo/`. The search stops at the root of the Git repository, so a `.solo/` from another project is never used by mistake. If no `.solo/` is found, the command tells you to run `shape init`.

---

## 🧩 Compatibility

The CLI works in any terminal. The slash commands and agent behavior depend on your AI IDE reading `.solo/AGENTS.md` and the rules files (`.cursorrules`, `.windsurfrules`):

| Environment | Status |
| :--- | :--- |
| Cursor |  |
| Windsurf | |
| Claude |  |
| GitHub Copilot |  |
| Other tools | Not tested. Paste the prompt from `shape prompt` manually. |

If an environment does not read `@.solo/AGENTS.md`, the agent won't have the rules. The `shape prompt` output always includes the full instructions, so it works as a fallback.

## 📄 License

MIT
