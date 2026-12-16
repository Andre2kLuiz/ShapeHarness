# ShapeHarness 🎯

![ShapeHarness demo](docs/demo.gif)

🌎 **Language:** [English](README.md) | [Português (Brasil)](README.pt-BR.md)

**A lightweight, token-efficient AI Agent Harness for solo developers, powered by Shape Up and Vertical Slicing.**

Most AI development frameworks (like BMAD) are designed for multi-person teams, generating dozens of heavy markdown files that bloat your LLM's context window and burn tokens fast. **ShapeHarness** cuts the bureaucracy down to **3 core files** (`PITCH.md`, `SLICES.md`, `AGENTS.md`) and **4 focused agent modes**, keeping solo developers and AI coding assistants locked onto shipping a working MVP fast.

---

## 🧠 Why ShapeHarness?

- **Zero Context Bloat:** injects only the slice you are building right now, saving tokens and reducing hallucinations.
- **Shape Up Mindset:** define an **Appetite** (fixed time budget), **Rabbit Holes** (risks) and **No-Gos** (what you won't build) before writing code.
- **Vertical Slicing:** builds end-to-end features one slice at a time, instead of disconnected layers.
- **Circuit Breaker:** if a slice runs past its appetite, reshape the problem instead of extending the deadline.
- **Pure Python CLI:** standard library only, with prompts copied to your clipboard and slash commands for your AI IDE.

---

## 📚 Methodology

ShapeHarness adapts the **Shape Up** method, created by Ryan Singer at Basecamp and published for free at [basecamp.com/shapeup](https://basecamp.com/shapeup). The book was written for product teams. ShapeHarness applies its main ideas to a solo developer working with an AI assistant:

- **Appetite vs. estimate:** start from a time budget and shape the solution to fit it.
- **Fixed time, variable scope:** the deadline is fixed; scope is what gets cut.
- **Pitch:** problem, appetite, solution, rabbit holes and no-gos, written before building.
- **Integrate one slice:** build a feature end to end before expanding.
- **Circuit breaker:** a project that exceeds its appetite is reshaped, not extended.
- **Definition of done:** a slice is done only when it works end to end in the real flow and was tested manually.

For larger teams, use the original method.

---

## ✅ Requirements

- Python 3.9 or newer
- Git (ShapeHarness uses the Git root to locate `.solo/`)
- Optional: `xclip`, `xsel` or `wl-copy` on Linux, for automatic clipboard copy

---

## 🚀 Installation

### Recommended (global CLI via `pipx`, which avoids the PEP 668 restriction on Linux)
```bash
pipx install git+https://github.com/Andre2kLuiz/ShapeHarness
```

### Or inside a virtual environment (`.venv`)
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install git+https://github.com/Andre2kLuiz/ShapeHarness
```

To install a specific version, add the tag at the end, for example `@v0.5.11`.

For local development, clone the repository and run `pip install -e .`.

---

## 🛠️ Workflow

New here? Follow the step-by-step guide in [docs/TUTORIAL.en.md](docs/TUTORIAL.en.md), or run `shape tutorial` at any point to see the next step for your project.

### 1. Initialize your project
```bash
shape init
```
This creates `.solo/` (with `PITCH.md`, `SLICES.md` and `AGENTS.md`) and the IDE rule files `.cursorrules`, `.windsurfrules`, `CLAUDE.md` and `AGENTS.md`.

- Inside a Git repository, `.solo/` is created at the **repository root**, even if you run the command from a subfolder.
- Outside a Git repository, it is created in the current directory.
- If `.cursorrules`, `.windsurfrules`, `CLAUDE.md` or `AGENTS.md` already exist, ShapeHarness **appends** its rules inside a marked block and leaves your content untouched.

### 2. Shape & Slice your MVP
```bash
shape prompt shaper
```
Paste the prompt into your AI chat (or type /shaper). The Shaper runs a 2-turn discovery interview (purpose, pain point and success criterion in Turn 1; appetite, rabbit holes, no-gos and tech stack in Turn 2) to prevent aimless Vibe Coding before filling PITCH.md.

Once `PITCH.md` is ready, split it into 3–5 vertical slices:
```bash
shape prompt slicer
```

### 3. Build one slice at a time (clean context)
Open a fresh chat in your IDE and get the prompt for the **next pending slice**:
```bash
shape prompt next
```
*(Or pick a slice with `shape prompt builder --slice 1` or `/builder 1`. Slice numbers outside the valid range are rejected, and the message shows the valid range.)*

If the slice doesn't fit the appetite, the Builder cuts details and records what was left out. It does not extend the deadline. If the appetite is exceeded, the circuit breaker sends you back to the Shaper (`/shaper`).

A slice is done when it works end to end in the real flow and was tested manually. Then mark it:
```bash
shape done 1
shape status
```
shape status displays your cycle as a terminal Kanban board (FAZENDO [WIP: 1], A FAZER, and CONCLUÍDO), keeping your focus locked on one slice at a time.

When every slice is done, `shape prompt next` tells you the cycle is complete.

### 4. Review and start the next cycle (V2, V3...)
```bash
shape prompt review
```
The Reviewer looks at edge cases: invalid input, empty states, limit values and validation failures.

When the cycle is complete, archive it and start the next one:
```bash
shape cycle v1
```
The name is the cycle you are **closing**, not the next one. The command moves the current `PITCH.md` and `SLICES.md` to `.solo/archive/v1/` and creates new templates. It asks for confirmation; use `shape cycle v1 --yes` to skip the prompt. Cycle names may contain only letters, numbers, `.`, `_` and `-`, and must start with a letter or number.

### 5. Update IDE rules
If you installed a newer version of ShapeHarness, refresh the rules files:
```bash
shape hooks
```
Only the ShapeHarness block is replaced; the rest of each file is preserved.

> **Note:** templates are copied on `shape init` and `shape cycle`. Projects created with older versions keep their existing files. To use newer sections, such as Rabbit Holes or the definition of done, edit the files by hand or start a new cycle. `shape status` warns about missing sections.

---

## 📋 Command Reference

| Terminal CLI | AI Chat Slash Command | Description |
| :--- | :--- | :--- |
| `shape init` | — | Initializes `.solo/` templates and IDE rule files (at the Git root, if any) |
| `shape help` | `/help` | Shows the full workflow and command guide |
| `shape prompt shaper` | `/shaper` | Runs a 2-turn discovery interview, cuts scope and fills `PITCH.md` |
| `shape prompt slicer` | `/slicer` | Breaks `PITCH.md` into vertical slices |
| `shape prompt next` | `/builder [N]` | Builds the next pending slice (or slice N) |
| `shape prompt review` | `/review` | Reviews edge cases, bugs and scope creep |
| `shape done <N>` | — | Marks slice `<N>` as completed `[x]` |
| `shape status` | `/status` | Displays current cycle progress as a Kanban board (`WIP: 1`) |
| `shape tutorial` | — | Shows the next step, based on the project state |
| `shape cycle <name>` | — | Archives the cycle you are closing and resets `.solo/` (asks for confirmation; `--yes` skips it) |
| `shape hooks` | — | Updates the rules in `.cursorrules`, `.windsurfrules`, `CLAUDE.md` and `AGENTS.md` |
| `shape --version` | — | Shows installed version (`ShapeHarness 0.5.15`) |

*(Add `--no-copy` to any `shape prompt` command to print without copying to the clipboard.)*

### Running commands from subfolders

Commands such as `status`, `done`, `prompt`, `cycle`, `hooks` and `tutorial` search upward from the current directory until they find `.solo/`. The search stops at the Git repository root, so a `.solo/` from another project is never used by mistake.

---

## 🧪 Example

[`examples/lista-de-tarefas`](examples/lista-de-tarefas/README.md) shows a finished cycle: a V1 archived and a V2 in progress, with the artifacts the method produces.

---

## 🧩 Compatibility

The CLI works in any terminal. The slash commands and the agents' behavior depend on your AI IDE reading the rules files.

| Environment | Rules file | Status |
| :--- | :--- | :--- |
| Cursor | `.cursorrules` | To be verified |
| Windsurf | `.windsurfrules` | To be verified |
| Claude Code | `CLAUDE.md` | To be verified |
| Other tools | `AGENTS.md` (root or `.solo/`) | Not tested. Paste the output of `shape prompt` manually. |

If your environment doesn't read `@.solo/AGENTS.md`, paste the contents of that file into the chat along with the prompt.

---

## 📄 License

MIT. See [LICENSE](LICENSE).