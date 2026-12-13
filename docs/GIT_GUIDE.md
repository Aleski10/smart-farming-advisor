# Git and GitHub Guide: from zero to a perfect team repository

Follow the steps in order. **Part A is done once by the team leader.** **Part B is done once by every member.**
**Part C is repeated for every piece of work.** Commands work in Git Bash or the VS Code terminal on Windows,
and in Terminal on Mac or Linux. Where they differ, both are shown.

Words you will see:
**repository (repo)** = the project folder tracked by Git. **commit** = a saved snapshot with a message.
**branch** = your own copy of the work. **push** = send your commits to GitHub. **pull request (PR)** = a request to add your branch to `main`.
**main** = the official, working version of the project.

---

## Part A: Team leader (once, about 15 minutes)

### A1. Install and set your name
1. Install Git: https://git-scm.com/downloads (accept the defaults).
2. Open a terminal and run (use the same email as your GitHub account):
```bash
git config --global user.name "Your Full Name"
git config --global user.email "you@example.com"
```

### A2. Create the repository
1. On github.com click **+ → New repository**.
2. Name: `smart-farming-advisor`. Choose **Private**.
3. **Do not** tick "Add a README", ".gitignore" or "license" (the project already has them).
4. Click **Create repository**. Keep the page open; you need the URL.

### A3. Put the project in it
1. Unzip `smartfarm_final.zip`. Open a terminal **inside the `smartfarm` folder** (VS Code: File → Open Folder, then Terminal → New Terminal).
2. Run these one at a time:
```bash
git init
git add .
git status
```
3. **Stop and read the `git status` list.** You must **not** see `.env`, `venv/`, or `__pycache__`. (`.gitignore` hides them.) If you do see `.env`, do not continue; ask for help.
4. Then:
```bash
git commit -m "Initial commit: Smart Farming Advisor"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/smart-farming-advisor.git
git push -u origin main
```
5. GitHub may ask you to sign in in a browser window. Do that. If it asks for a password, it needs a personal access token (GitHub → Settings → Developer settings → Personal access tokens → Generate, tick `repo`) instead of your normal password.
6. Refresh the GitHub page: you should see all the files.

### A4. Invite everyone
Repo → **Settings → Collaborators → Add people** → type each member's GitHub username → role **Write**. Members get an email; they must accept.

### A5. Protect `main`
Repo → **Settings → Branches → Add branch ruleset (or rule)** → target `main` → tick **Require a pull request before merging** and **Require approvals: 1**.
If the option is greyed out (private repos on the free plan can't use it), agree this as a team rule instead: **nobody pushes straight to `main`**.

### A6. Create the task issues
Repo → **Issues → New issue**. Make one issue per member, titled `Part 1: Weather data and API handling` and so on. Paste that part's checklist from `docs/TASKS.md` into it and assign the member. This gives you a visible plan.

### A7. Turn on auto-reviewers (optional)
Open `.github/CODEOWNERS`, replace `@member1` etc. with real usernames, remove the leading `#` on each line, commit and push on a branch via a PR (Part C).

---

## Part B: Every member (once, about 20 minutes)

1. Install **Git** and **Python 3.9+**. On Windows tick "Add Python to PATH" during install. Install VS Code if you like.
2. Set your identity (your own name, so the commits show **you**):
```bash
git config --global user.name "Your Full Name"
git config --global user.email "the-email-on-your-github-account"
```
3. Accept the invitation email (or go to the repo link and press Accept).
4. Clone the project into a folder you choose (not inside another Git folder):
```bash
git clone https://github.com/LEADER-USERNAME/smart-farming-advisor.git
cd smart-farming-advisor
```
5. Create your own virtual environment and install packages:
```bash
python -m venv venv
venv\Scripts\activate            # Windows
# source venv/bin/activate       # Mac / Linux
pip install -r requirements.txt
```
6. Make your private key file: copy `.env.example` to a new file named `.env` and put your own Gemini key in it
   (`GEMINI_API_KEY=...`, no quotes). Get a key at aistudio.google.com/apikey. **Never commit or share `.env`.**
7. Check everything:
```bash
python scripts/check_setup.py
```
   You want no FAIL lines. WARN lines about `.env` or Git identity mean fix them before continuing.
8. Run the app: `streamlit run app.py`
9. Read your study guide, then `docs/PROJECT_DOCUMENTATION.md`.

---

## Part C: The workflow for every piece of work

Do exactly this loop each time. It prevents almost every Git problem.

### C1. Start from the latest `main`
```bash
git checkout main
git pull
```

### C2. Make your own branch
Name it `partN-what-you-do`, in lower case with hyphens:
```bash
git checkout -b part3-cool-night-alert
```

### C3. Do the work (edit only your own files)
Your files are listed in `docs/GROUP_PLAN.md` and your study guide. If you must change someone else's file,
tell them first or ask them to review the PR.

### C4. Test before you commit
```bash
python -m unittest discover -s tests -t .
streamlit run app.py
```
All tests must say **OK**, and your feature must work in the app. Add or update a test for your change.

### C5. Look at what changed
```bash
git status
git diff
```
Check that only files you meant to change are listed. `.env` must never appear.

### C6. Commit
```bash
git add modules/weather_alerts.py tests/test_alerts_and_calendar.py
git commit -m "Part 3: add cool-night advisory"
```
Message format: **`Part N: short description in the present tense`**. Examples:
`Part 1: retry weather request once on timeout`, `Part 4: validate farmer name with regex`, `Part 6: add hottest-hour KPI`.
Several small commits are better than one huge one.

### C7. Push your branch
```bash
git push -u origin part3-cool-night-alert
```
(After the first push, plain `git push` is enough for that branch.)

### C8. Open a pull request
1. Go to the repo on GitHub. A yellow banner shows **Compare & pull request**. Click it.
2. The template appears. Fill it in: your name, the part, what you did, files changed, how you tested.
3. Add a screenshot if the change is visible in the app.
4. On the right, under **Reviewers**, choose another member. Click **Create pull request**.

### C9. Reviewing someone else's PR
1. Open the PR → **Files changed**. Read the changes. Click a line to leave a comment if something is unclear.
2. Optional but best: test it. `git fetch` then `git checkout their-branch-name`, run the tests and the app, then `git checkout main`.
3. Click **Review changes → Approve → Submit**.

### C10. Merge
When it is approved, the PR author clicks **Squash and merge → Confirm**. (Squash makes one clean commit that keeps the author's name.)
Then press **Delete branch**.

### C11. Update your computer
```bash
git checkout main
git pull
```
Now go back to C1 for the next task.

---

## Part D: When two people change the same lines (a "merge conflict")

**How to avoid them:** each part lives in its own files. The only shared files are `app.py`, `requirements.txt`, `README.md`
and `docs/CONTRIBUTIONS.md`. For `CONTRIBUTIONS.md`, edit **only your own section**. For the others, tell the group before changing them.

**If it happens** (GitHub says "This branch has conflicts"):
```bash
git checkout main
git pull
git checkout your-branch
git merge main
```
Git lists the conflicted files. Open each in VS Code: you will see `<<<<<<<`, `=======`, `>>>>>>>` markers and buttons
**Accept Current / Accept Incoming / Accept Both**. Choose the correct lines (ask the other author if unsure), make sure no markers remain, then:
```bash
python -m unittest discover -s tests -t .
git add the-fixed-file
git commit -m "Part N: resolve merge conflict with main"
git push
```

---

## Part E: Documenting your contribution (every merged PR)

1. Open `docs/CONTRIBUTIONS.md`, find **your** section, and add a row: date, PR link, what you did, how you tested it.
2. Commit it on your branch (before merging) or in a tiny follow-up PR: `Part N: update contributions log`.
3. Keep your PR descriptions clear. They are your evidence.
4. If you change how something works, update the matching section in `docs/PROJECT_DOCUMENTATION.md` and your guide.
5. Evidence your lecturer can check: GitHub → **Insights → Contributors** and **Pull requests → Closed**, or in a terminal:
```bash
git shortlog -sn          # commits per person
git log --author="Your Name" --oneline
```
If your commits show under the wrong name (or "unknown"), your `git config user.email` doesn't match your GitHub email. Fix the config, and add the email in GitHub → Settings → Emails.

---

## Part F: Final checklist before presenting (leader runs it)

- [ ] Every member has at least **2 merged pull requests** and **1 review** (Insights → Contributors).
- [ ] Every member's section in `docs/CONTRIBUTIONS.md` is filled in.
- [ ] `main` has no open conflicts; all tests pass: `python -m unittest discover -s tests -t . -v`
- [ ] Search the repo (press `/` or use the search box) for your Gemini key text: it must not appear anywhere.
- [ ] **Fresh-clone test** on a different folder or computer:
```bash
git clone https://github.com/LEADER-USERNAME/smart-farming-advisor.git test-clone
cd test-clone
python -m venv venv && venv\Scripts\activate
pip install -r requirements.txt
python scripts/check_setup.py
streamlit run app.py
```
- [ ] Tag the finished version:
```bash
git checkout main
git pull
git tag -a v1.0 -m "Final submission"
git push origin v1.0
```
- [ ] Put the repo link in your submission (make the repo Public only if your course allows it).
- [ ] Rehearse the demo once from the cloned copy (`docs/PRESENTATION_PLAN.md`).

---

## Part G: Problems and fixes

| Message or problem | What it means and what to do |
|---|---|
| `fatal: not a git repository` | You are in the wrong folder. `cd` into the project folder (the one containing `app.py`). |
| `Authentication failed` / password rejected | Use a personal access token instead of your password, or sign in through the browser prompt. |
| `rejected ... fetch first` / `non-fast-forward` | Someone else updated the branch. Run `git pull`, then `git push` again. |
| `Your local changes would be overwritten` | Commit your work first (`git add`, `git commit`), then `git pull`. |
| I committed on `main` by mistake | Before pushing: `git branch part3-my-work` then `git reset --hard origin/main` then `git checkout part3-my-work`. Your commit is now on the new branch. If you already pushed, tell the leader. |
| `git status` shows `.env` | Stop. Do not `git add` it. Check that `.gitignore` is in the folder. If `.env` was already committed or pushed: **revoke the key** in Google AI Studio, create a new one, and tell the leader. Deleting the file does not remove it from history. |
| `ModuleNotFoundError` | Your venv is not active or packages are missing: activate it and run `pip install -r requirements.txt`. |
| `LF will be replaced by CRLF` warning | Harmless on Windows. Ignore it. |
| A PR shows hundreds of changed lines | Probably line endings or a re-saved file. Ask the leader before merging. |
| Streamlit shows an old version | Press **R** in the browser tab, or stop with Ctrl+C and run `streamlit run app.py` again. |
| Tests fail only on my laptop | Run `python scripts/check_setup.py`, and make sure you are on the latest `main` (`git pull`). |

---

## One-page cheat card (print this)

```
FIRST TIME   git clone <url>   →   python -m venv venv   →   activate   →   pip install -r requirements.txt
             copy .env.example to .env (add key)   →   python scripts/check_setup.py

EVERY TASK   git checkout main  &&  git pull
             git checkout -b partN-what-i-do
             ...edit your files...
             python -m unittest discover -s tests -t .
             git status
             git add <your files>
             git commit -m "Part N: what I did"
             git push -u origin partN-what-i-do
             open Pull Request on GitHub → reviewer approves → Squash and merge → delete branch
             git checkout main  &&  git pull

NEVER        commit .env  |  push to main directly  |  use `git add .` without checking `git status`
```
