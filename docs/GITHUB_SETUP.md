# GitHub repository setup

This document walks through creating the GitHub repository and obtaining the
anonymised URL for double-blind peer review.

## Step 1 — Create the repository

1. Sign in at <https://github.com>.
2. Click **New repository**.
3. Repository name: `chatgpt-learning-agency-2026`
4. Description: `Reproduction package for the AI-Mediated Learning Agency manuscript (Sadegh-Zadeh, Social Psychology of Education, 2026)`
5. Visibility: **Public**.
6. Do **not** initialise with README, .gitignore, or LICENSE — they are
   already in this package.
7. Click **Create repository**.

## Step 2 — Push the package contents

From your local machine, in the directory containing this folder:

```bash
cd chatgpt-learning-agency-2026

# Initialise git (no existing history — fresh start)
git init

# Configure committer (use a clean professional identity)
git config user.name  "Seyed-Ali Sadegh-Zadeh"
git config user.email "your.email@example.com"

# First commit
git add .
git commit -m "Initial release: reproduction package for AI-Mediated Learning Agency manuscript"

# Add the GitHub remote and push
git branch -M main
git remote add origin https://github.com/USERNAME/chatgpt-learning-agency-2026.git
git push -u origin main
```

Replace `USERNAME` with your GitHub username and `your.email@example.com` with
your email.

## Step 3 — Tag a release

After pushing, on the GitHub web interface:

1. Click **Releases** → **Draft a new release**.
2. Tag version: `v1.0.0`
3. Release title: `Initial release — manuscript submission`
4. Description: brief note linking to the OSF project.
5. **Publish release**.

This produces a stable URL of the form
`https://github.com/USERNAME/chatgpt-learning-agency-2026/releases/tag/v1.0.0`
which can be cited.

## Step 4 — Generate the anonymised URL for peer review

For double-blind peer review, the GitHub URL itself reveals the author's
GitHub username. Use **anonymous.4open.science**, a free service that
mirrors a GitHub repository under an anonymous URL.

1. Go to <https://anonymous.4open.science>.
2. Paste the GitHub repository URL.
3. Click **Anonymize**.
4. Copy the resulting anonymous URL — it looks like
   `https://anonymous.4open.science/r/chatgpt-learning-agency-2026-XXXX/`.

This anonymous URL goes in the blinded manuscript. The reviewer can browse
the entire codebase without seeing the author's GitHub identity.

## Step 5 — Optional: Zenodo archival DOI

For long-term archival and a citable DOI:

1. Sign in at <https://zenodo.org> with your GitHub account.
2. In **GitHub** settings, toggle on the `chatgpt-learning-agency-2026`
   repository.
3. Make a new release on GitHub (or re-tag an existing one). Zenodo will
   automatically archive the snapshot and mint a DOI.
4. The DOI looks like `10.5281/zenodo.XXXXXXX` and resolves to the archived
   release.

The DOI can then be added to the OSF project and to `CITATION.cff`.

## Step 6 — Connect to OSF (optional)

OSF can mirror the GitHub repository under a project component. See
`OSF_PROJECT_SETUP.md` step 4 for instructions.

## Cleanliness verification

Before pushing, run the following checks to make sure no unintended content
is committed:

```bash
# 1. Confirm no raw data is staged
git status -s | grep -E "wave[12]_data\.xlsx" && echo "WARNING: raw data staged" || echo "OK: no raw data"

# 2. Confirm no virtual environment is staged
git status -s | grep -E "\.venv|venv/|__pycache__" && echo "WARNING: venv staged" || echo "OK: no venv"

# 3. Confirm no editor temp files
git status -s | grep -E "\.swp|~$|\.DS_Store" && echo "WARNING: temp files staged" || echo "OK: no temp files"

# 4. Confirm script files use relative paths only
grep -rn "/home\|C:\\\\\\\\Users\|/Users/" code/*.py && echo "WARNING: absolute paths" || echo "OK: relative paths only"
```

All four checks should report `OK`.
