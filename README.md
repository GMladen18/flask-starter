# My Flask App 🐍

A tiny website you can run on your own computer and change however you like.
It starts as a "Hello, World!" example that remembers names in a small database (SQLite),
and you turn it into **your own idea** with the help of Claude Code.

🇧🇬 [Прочети на български](README.bg.md)

## 1. Open a terminal

- **Windows:** press the Windows key, type `PowerShell`, press Enter.
- **Mac:** press `Cmd + Space`, type `Terminal`, press Enter.
- **Linux:** press `Ctrl + Alt + T`.

## 2. Install uv (one time only)

`uv` is a small tool that installs Python for you and runs the project.
Copy the line for your computer, paste it into the terminal, press Enter.

**Windows (PowerShell):**
```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

**Mac and Linux:**
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Now **close the terminal and open a new one**, then check that it worked:
```bash
uv --version
```
You should see something like `uv 0.x.x`.

## 3. Get the project

The team shares its work through **GitHub**. You need a free [GitHub](https://github.com/) account and two tools:
**Git** (saves versions of the project) and the **GitHub CLI** `gh` (lets Claude send your work to the team).

### Install Git and the GitHub CLI (one time only)

- **Windows:** install **Git for Windows** from [git-scm.com/downloads/win](https://git-scm.com/downloads/win).
  Run the installer and click *Next* on every screen (keep the defaults). Claude Code needs it too.
  Then, in PowerShell: `winget install --id GitHub.cli` (no `winget`? Use the installer from [cli.github.com](https://cli.github.com/)).
- **Mac:** run `git --version`. If it offers to install the developer tools, click *Install*.
  Then install `gh` from [cli.github.com](https://cli.github.com/) (or `brew install gh` if you use Homebrew).
- **Linux:** check with `git --version` (install the `git` package if it is missing), then follow
  [the GitHub CLI install steps](https://github.com/cli/cli#linux--bsd).

**Close the terminal and open a new one**, then connect `gh` to your GitHub account:
```bash
gh auth login
```
Choose **GitHub.com**, **HTTPS**, *Yes* to "Authenticate Git with your GitHub credentials", and **Login with a web browser**.
Copy the code it shows, press Enter, and paste the code in the browser.

### One teammate: make the team's copy (a fork)

1. Open [https://github.com/GMladen18/flask-starter](https://github.com/GMladen18/flask-starter) and click **Fork** (top right). Pick your account as *Owner*, give it a name
   (for example `our-recipe-app`) and click **Create fork**. This is now your team's own project.
2. In your fork, open the **Actions** tab and click **I understand my workflows, go ahead and enable them**.
   This lets GitHub run the tests on every change. (Skip it and nothing can ever be added to `main`.)
3. Add the teammates (and your mentor): **Settings → Collaborators → Add people**. They must accept the invitation
   they get by email.
4. Copy the fork to your computer (next part), then protect `main` by running this once inside the project folder
   (put in your GitHub name and the fork's name):
   ```bash
   gh api repos/<your-github-name>/<fork-name>/rulesets --method POST --input .github/rulesets/protect-main.json
   ```
   Now nobody, not even you, can change `main` directly: every change arrives as a *pull request* that passes the tests
   and that a teammate approves. Working alone? Add your mentor as a collaborator, so somebody can approve your work.

### Everyone: copy the team's fork to your computer

Open **your team's fork** on GitHub (not the original template!), click the green **Code** button, copy the address,
and run in the terminal:
```bash
git clone <address>
cd <fork-name>
```
(Don't use **Download ZIP**: without Git, `/save` and `/sync` can't share your work.)

## 4. Run it

```bash
uv run flask --app flask_template init-db
uv run flask --app flask_template run --debug --port 8000
```

The first command creates the database (you only need it once). The second starts the app.
The first time, this takes a minute: it downloads Python and Flask. After that it starts instantly.

Now open **http://localhost:8000** in your browser. 🎉

To stop the app, go to the terminal and press `Ctrl + C`.

## 5. Build your own idea with Claude Code

[Claude Code](https://code.claude.com/docs/en/overview) is an AI helper that writes the app with you.
You don't need a Claude account: your mentor gives you a key (see below). (Full official guide: [Terminal guide for new users](https://code.claude.com/docs/en/terminal-guide).)

### Install Claude Code (one time only)

**Windows:** you need Git for Windows (step 3).
Then open **PowerShell** (`Win + X`, then *Windows PowerShell*; the line must start with `PS`) and run:
```powershell
irm https://claude.ai/install.ps1 | iex
```

**Mac and Linux:** in the terminal run:
```bash
curl -fsSL https://claude.ai/install.sh | bash
```

It shows no progress while it downloads, so wait until you see **"Claude Code successfully installed!"**.
Then **close the terminal and open a new one** and check:
```bash
claude --version
```

### Add your key (one time only)

This project talks to the AI through **OpenRouter**. Your mentor gives you a key: a secret password that starts
with `sk-or-`. In the project's `.claude` folder (next to `settings.json`) create a new file called
`settings.local.json` with this content, and paste your key between the quotes:

```json
{
  "env": {
    "ANTHROPIC_AUTH_TOKEN": "sk-or-v1-paste-your-key-here"
  }
}
```

This file stays on your computer only: it is in `.gitignore`, so `/save` never shares it.
Never paste the key anywhere else (not in code, chats or screenshots).

### Start it

Go into the project folder (step 3) and run:

```bash
claude
```

Type `/status` to check that it uses OpenRouter.

**First start asks for a theme and a "login method"?** That first screen does not read the key from the file yet.
Don't pick a login method. Press `Ctrl + C` and start it once with the key typed in the terminal:

- **Mac / Linux:** `ANTHROPIC_AUTH_TOKEN="sk-or-v1-your-key" claude`
- **Windows (PowerShell):** `$env:ANTHROPIC_AUTH_TOKEN="sk-or-v1-your-key"; claude`

After that, plain `claude` works.

A few things to know: you can't click in the terminal (use the arrow keys); `Esc` stops Claude if it is busy;
`/help` shows the commands; type `exit` to leave.

The first time, it will **interview you** about your idea, in Bulgarian or English, as you prefer.
You don't need to know anything technical: just describe what you want to make.
At the end it writes your idea and a step-by-step plan into a file called `PROJECT.md`.

Then type `/next`. It builds your app one small step at a time and checks that it works.
Open **http://localhost:8000** (step 4) to see each change. Want to change the idea later? Type `/new-project`.

### Team roles

Each teammate picks a role. Claude asks which one you have and focuses on that part of the project:

| Role | Does | Starts with |
|------|------|-------------|
| Product owner | Defines the idea and the plan (`PROJECT.md`) | the interview above (`/new-project`) |
| Designer / frontend | Colours, fonts, animations, JavaScript | `/new-design` |
| Backend developer | Data, logic and tests | the build plan in `PROJECT.md` |

### Handy commands

| Type | What happens |
|------|--------------|
| `/next` | Builds the next item of your plan and tells you where to look |
| `/add-feature` | You have a new idea? A short chat adds it to the plan |
| `/save` | Checks your work, saves it on your branch and opens a pull request for the team |
| `/review` | Look at a teammate's pull request: Claude explains it, you approve and merge it (or ask for changes) |
| `/sync` | Brings the team's finished work into your branch (do this before you start) |
| `/new-design` | Design the whole app or one page/part: 3 options to compare in the browser (see below) |

Claude also tidies your code and runs the tests automatically, and it won't say "done" while the tests fail.
To fill the app with sample content, run `uv run flask --app flask_template seed-db` (after `init-db`).

### How the team shares work

- **Your own branch.** Everybody works on their own copy of the code, a *branch* called `student/<your-name>`.
  Claude makes it the first time you type `/save`. `main` is the team's finished version.
- **`/save`** saves your work, brings in what teammates already finished, sends it to GitHub and opens a
  **pull request**: a request to add your work to `main`. Claude gives you its link.
- **GitHub checks it.** It runs the tests on your pull request. After a few minutes you see a green ✓ (or a red ✗:
  ask Claude to fix it and `/save` again).
- **A teammate reviews it** with **`/review`**. Claude explains your changes to them in plain words; they approve it and
  it is merged into `main`, or they ask for changes (fix them and `/save` again).
- **Everyone types `/sync`** to get the merged work into their own branch. Do it every time you start working.
- **Updates from the template:** when your mentor says the template has improvements, type `/sync` and ask Claude
  to "get the template updates". They reach `main` through a pull request like everything else.

Small pull requests are easier to review: `/save` after every finished step.

### Make it beautiful: 3 designs to choose from

The designer types `/new-design`. You can design **the whole app** or **just one page or part** of it
(for example "the home page", "the header" or "the recipe cards"). Claude asks a few short questions, in Bulgarian
or English: mood, colours, movement and what matters most on the screen.

Then Claude looks for inspiration among award-winning websites on [Awwwards](https://www.awwwards.com/) and builds
**3 different designs** (A, B and C), using tested colour palettes, font pairings and taste rules (adapted from
[Taste Skill](https://github.com/Leonxlnx/taste-skill)) so they don't look generic. Start the app and open:

**http://localhost:8000/design-lab**

You see the three designs side by side. Use the **Phone / Computer** buttons to see them at both sizes, and
"Open design A on its own" to try the animations full screen. Then tell Claude what you want:

- "I like B": Claude applies B to the real app.
- "The layout of A with the colours of C": Claude mixes them and shows you the mix.
- "B, but less pink and bigger titles": Claude changes B, and you refresh the page.
- "None of them": say what you don't like, and Claude makes 3 new ones.

When you have chosen, Claude puts the design into the real pages, writes it down in `DESIGN.md` and removes the drafts.
The design lab only works on your computer while you develop. It is never part of the finished site.

Designs can use ready-made **JavaScript libraries** for animations, smooth scrolling, sliders, charts, icons or 3D
(for example GSAP, Swiper or Three.js) and fonts from Google Fonts. There is nothing to install: they load from the internet.

#### For the designer: install Node.js (one time only)

The Awwwards inspiration and the browser preview need **Node.js 22.13 or newer**. Without it, `/new-design` still works,
just without the Awwwards search. Install the **LTS** version from [nodejs.org](https://nodejs.org/), open a new terminal and check:
```bash
node --version
```
The first time you start `claude` after that, it asks whether to use the **awwwards** server from this project: choose *Yes*.
Type `/mcp` to check that it says *connected*. (The Awwwards server is a free community tool, not made by Awwwards.
Claude only takes ideas from those sites, never their texts, pictures or code.)

**Optional:** let Claude look at the designs itself in a real browser, at phone and computer size:
```bash
claude mcp add playwright -- npx @playwright/mcp@latest
```

> Changing what the app remembers (new kind of information) may reset the database. Claude will tell you before it does.

## 6. Change something yourself

Open the project folder in an editor (for example [VS Code](https://code.visualstudio.com/)).
Edit `flask_template/templates/hello/index.html`, save the file, and refresh the browser. The page changes right away.

| File | What it does |
|------|--------------|
| `flask_template/__init__.py` | Creates and configures the app (`create_app`) |
| `flask_template/controllers/` | The pages (routes): receive a request, return a page |
| `flask_template/models/` | Database queries (all the SQL lives here) |
| `flask_template/db.py` | Opens the database connection |
| `flask_template/schema.sql` | The shape of the database |
| `flask_template/seed.py` | Sample content for the database (`seed-db`) |
| `flask_template/templates/` | What the pages look like (HTML) |
| `flask_template/static/css/style.css` | Colors, fonts and layout (CSS). The design variables are at the top |
| `flask_template/static/js/` | JavaScript: animations and interactions (libraries are allowed) |
| `flask_template/templates/design_lab/` | Design drafts (A, B, C) shown at `/design-lab`, deleted after you choose |
| `tests/` | Automatic checks (run with `uv run pytest`) |
| `PROJECT.md` | Your idea and build plan (created by the interview) |
| `DESIGN.md` | How the app should look (created by the design interview) |
| `CLAUDE.md` | Instructions that tell Claude how this project is organized |
| `.claude/rules/` | Short rules Claude follows for each part (pages, database, HTML, tests) |
| `.claude/skills/` | The commands: `new-project`, `new-design`, `next`, `add-feature`, `save`, `sync` |
| `.github/` | GitHub settings: the tests that run on every pull request, and the rule that protects `main` |
| `.claude/hooks/` | Automatic tidy-up after edits and the "tests must pass" check |
| `.mcp.json` | Extra tools for Claude: the Awwwards design inspiration server |
| `instance/flask_template.sqlite` | The database itself (created by `init-db`) |

To start over with an empty database, stop the app and run `uv run flask --app flask_template init-db` again.

## Something went wrong?

| Problem | Fix |
|---------|-----|
| `uv: command not found` / `'uv' is not recognized` | Close the terminal and open a new one. Still not working? Repeat step 2. |
| `No such file or directory` / `Cannot find path` | You are in the wrong folder. Repeat the `cd` command in step 3. |
| `Address already in use` | The app is already running in another terminal window. Close it, or press `Ctrl + C` there. |
| Windows says scripts are disabled | Use the exact command from step 2, including `-ExecutionPolicy ByPass`. |
| `'irm' is not recognized` | You are in CMD, not PowerShell. Open PowerShell (`Win + X`, then *Windows PowerShell*). |
| `claude: command not found` / `'claude' is not recognized` | Close the terminal and open a new one. Still not working? Mac/Linux: run `echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.zshrc` (use `~/.bashrc` on Linux) and open a new terminal. Windows: see the [troubleshooting guide](https://code.claude.com/docs/en/terminal-guide#windows-troubleshooting). |
| `Claude Code on Windows requires either Git for Windows...` | Install Git for Windows (see step 3), then open a new PowerShell. |
| Claude asks you to log in, or says `401` / `Invalid API key` | Check the key in `.claude/settings.local.json` (copied completely, inside the quotes). Logged in to a Claude account before? Type `/logout` and start `claude` again. |
| `402` / "Insufficient credits" | The OpenRouter key has no credit left. Ask your mentor. |
| Install error with `<!DOCTYPE html>` | Run the command again. On Mac you can use `brew install --cask claude-code` instead. |
| `/mcp` shows *awwwards* as failed, or Claude says the Awwwards tools are missing | Check `node --version` (needs 22.13 or newer, see the design section), then restart `claude`. It still works without it, just without the inspiration search. |
| `/design-lab` says "Not Found" | Start the app with `--debug` (the command in step 4). The design lab only exists while developing. |
| `gh: command not found` / `'gh' is not recognized` | Close the terminal and open a new one. Still not working? Install the GitHub CLI again (step 3). |
| Push rejected: `protected branch` / `Changes must be made through a pull request` | You tried to save straight into `main`. Type `/save`: Claude moves your work to your own branch. |
| The pull request waits for `tests` forever | The fork's **Actions** are not turned on (step 3, "make the team's copy", point 2). |
| The pull request has a red ✗ | The tests failed. Ask Claude "why did the tests fail on GitHub?", fix it, `/save` again. |
| "You can't approve your own pull request" | That is on purpose: a teammate must approve it with `/review`. |
| The browser says "can't connect" | Make sure the terminal still shows `Running on http://127.0.0.1:8000`. |

Still stuck? Copy the red error text and ask your mentor.
