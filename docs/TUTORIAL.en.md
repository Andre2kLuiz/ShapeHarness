# Tutorial: from zero to your first cycle

This guide walks through the full ShapeHarness workflow with a sample project. Each step shows the command, the expected output and what to do if the output differs.

If you want to see a finished cycle before starting, check [`examples/lista-de-tarefas`](../examples/lista-de-tarefas/README.md).

---

## Before you start

You need:

- Python 3.9 or newer
- Git installed
- An AI-enabled IDE that reads project rules (Cursor or Windsurf, for example). The terminal works without AI, but the slash commands depend on it.

## Step 1: install

```bash
pipx install git+https://github.com/Andre2kLuiz/ShapeHarness
shape --version
```

**Expected:** `ShapeHarness 0.5.8` (or a newer version).

**If `pipx` is not found:** install it with `sudo apt install pipx` (Linux) or `brew install pipx` (macOS), then run `pipx ensurepath`. Close and reopen the terminal.

## Step 2: create the project

Create a Git repository for your app. ShapeHarness looks for `.solo/` from the current directory and stops at the Git root, so the repository matters.

```bash
mkdir my-list && cd my-list
git init -q
shape init
```

**Expected:** messages confirming the creation of `.solo/`, `.cursorrules` and `.windsurfrules`.

After that, the folder contains:

```
my-list/
├── .git/
├── .cursorrules
├── .windsurfrules
└── .solo/
    ├── PITCH.md
    ├── SLICES.md
    └── AGENTS.md
```

**If the command says `.solo/` already exists:** the project was already initialized. Use `shape status` to see the current state.

## Step 3: define the Pitch (Shaper)

The Pitch defines the problem, the appetite (how much time you will spend), the happy path, the risks and what will not be built. It is the starting point for everything else.

In the terminal, generate the prompt:

```bash
shape prompt shaper
```

The prompt is copied to your clipboard. Paste it into your IDE chat (`Ctrl+V`). The AI asks up to 3 short questions and then fills in `.solo/PITCH.md`.

Or type `/shaper` directly in the chat.

**Expected:** `PITCH.md` with the appetite, the happy path, the rabbit holes and the no-gos filled in.

**Tip:** pick a small appetite, 1 to 2 weeks. If the problem does not fit, cut scope instead of extending the deadline.

**How to know it worked:** the Pitch has a one-sentence problem, an explicit appetite, and at most 3 items in the happy path.

## Step 4: split into slices (Slicer)

With the Pitch ready, split the project into 3 to 5 vertical slices. Each slice delivers something that works end to end, not an isolated technical layer.

```bash
shape prompt slicer
```

Paste it into the chat (or use `/slicer`). The AI fills in `.solo/SLICES.md`.

**Expected:** `SLICES.md` with numbered slices, all marked `- [ ]`.

**Good slice example:** "Add a task with a title, save it to JSON and show it in the list". It has storage, logic and interface, and you can test it.

**Bad slice example:** "Create the database layer". Nobody can test that on its own.

**How to know it worked:** each slice can be tested manually, without depending on the others, except for the order.

## Step 5: build one slice at a time (Builder)

This is the main step. Each slice is built in a new chat, so the AI works only with the context it needs.

Get the prompt for the next pending slice:

```bash
shape prompt next
```

Open a **new chat** in your IDE and paste the prompt (or use `/builder 1`).

When the AI finishes, test the slice in the real flow: open the app, perform the action and check the result.

**If the slice does not fit the appetite:** the Builder cuts details and records what was left out. It does not extend the deadline.

**If the appetite is exceeded:** the circuit breaker sends you back to the Shaper. Use `/shaper` to reshape the problem before continuing.

## Step 6: mark the slice as done

After testing the slice:

```bash
shape done 1
shape status
```

**Expected:**

```
📊 Progresso do Ciclo Atual: 1/3 fatias concluídas.
  - [x] **Fatia 1 ...
  - [ ] **Fatia 2 ...
  - [ ] **Fatia 3 ...
```

**Note:** the status messages are currently in Portuguese. The output above shows what you will see.

**Careful:** mark only after testing. `[x]` means "works end to end in the real flow", not "the AI said it finished".

Repeat steps 5 and 6 for each slice.

## Step 7: review before closing

When the slices are ready, run the review:

```bash
shape prompt review
```

The Reviewer looks at the edges: invalid input, empty states, limit values and validation failures. Paste it into the chat or use `/review`.

## Step 8: close the cycle

When all slices are done, `shape prompt next` tells you the cycle is complete. To start the next one:

```bash
shape cycle v1
```

The command asks for confirmation. It archives the current `PITCH.md` and `SLICES.md` into `.solo/archive/v1/` and creates new templates.

To skip the confirmation, use `shape cycle v1 --yes`.

Then go back to step 3 for the next version's Pitch (V2).

---

## Common problems

| Symptom | Likely cause | What to do |
| :--- | :--- | :--- |
| `Pasta '.solo' não encontrada` | Command run outside the project | Enter the project folder or run `shape init` |
| `Fatia N inválida` | Slice number out of range | Check the total with `shape status` |
| `/builder` not recognized | IDE does not read `.cursorrules` | Check the file and restart the IDE |
| AI ignores the PITCH scope | Prompt pasted without the context | Confirm the new chat references `@.solo/PITCH.md` |
| Old project without Rabbit Holes | Created with an older version | Edit `PITCH.md` or start a new cycle. `shape status` warns about this |
| Permission or UTF-8 error | `.solo/` not writable, or file not UTF-8 | Fix the permission or save the file as UTF-8 |

## Next steps

- See a finished cycle in [`examples/lista-de-tarefas`](../examples/lista-de-tarefas/README.md).
- Read the original method at [basecamp.com/shapeup](https://basecamp.com/shapeup).
- See the full command table in the [README](../README.md).