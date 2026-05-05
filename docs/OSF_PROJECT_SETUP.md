# Open Science Framework (OSF) project setup

This document walks through creating the OSF project that pairs with this
GitHub repository, depositing the pre-registration, and obtaining the
anonymised peer-review URL referenced in the manuscript.

## Step 1 — Create the OSF project

1. Sign in at <https://osf.io> (free academic account).
2. Click **Create new project**.
3. Title: `AI-Mediated Learning Agency in Higher Education`
4. Description: paste the manuscript abstract.
5. Tags: `ChatGPT`, `latent profile analysis`, `higher education`,
   `self-regulated learning`, `AI literacy`, `pre-registered`.
6. Storage: leave on default OSF Storage.
7. Save. Note the project URL — it will look like
   `https://osf.io/AbCdE/` (5-character node id).

## Step 2 — Add components

OSF projects can have components (sub-projects). Create three:

1. **Pre-registration** — to hold the v1 and v2 pre-registration documents.
2. **Code and analysis pipeline** — link this to the GitHub repository (see
   step 4).
3. **Supplementary tables and figures** — for any output not in the manuscript.

For each component, click **Add Component** on the project dashboard.

## Step 3 — Deposit pre-registration

1. From the **Pre-registration** component, choose **Registrations** in the
   sidebar.
2. Click **Create new registration**.
3. Choose the **OSF Standard Pre-Data Collection Registration** form (or
   **OSF Preregistration**, the form name varies slightly by OSF version).
4. Upload `OSF_Preregistration_v3.docx` (which is the v2 amended pre-
   registration document) as a file.
5. Complete the form by copy-pasting the corresponding sections from the
   document.
6. Choose **No embargo** (or a 1-month embargo if you prefer to wait for the
   journal decision before publishing).
7. Submit. OSF will mint a registration DOI and a permanent URL.

## Step 4 — Connect the GitHub repository

OSF supports connecting GitHub repositories so users can browse code from
either platform.

1. From the **Code and analysis pipeline** component, go to **Settings →
   Add-ons**.
2. Enable **GitHub**.
3. Authorise OSF to access your GitHub account.
4. Select the repository `chatgpt-learning-agency-2026`.
5. Configure the linked branch (`main`).

The repository now appears in the OSF wiki and file tree.

## Step 5 — Generate the anonymised peer-review link

For double-blind peer review, OSF provides a **view-only link** that does not
reveal contributor names.

1. From the project dashboard, click **Contributors**.
2. Open the **View-only links** tab.
3. Click **Create new view-only link**.
4. Tick **Anonymise contributors**.
5. Save and copy the URL — it looks like
   `https://osf.io/AbCdE/?view_only=ZyXwVu`.

This is the URL that goes in the blinded manuscript abstract and Method.

## Step 6 — Update the manuscript with real URLs

Once steps 1–5 are complete, run a Find & Replace on the four Word documents
to substitute the placeholders with the real URLs.

Placeholders to replace:

| Placeholder                                                | Replacement                                                            |
| ---------------------------------------------------------- | ---------------------------------------------------------------------- |
| `https://osf.io/[anonymous]`                               | the anonymised view-only URL from step 5                               |
| `https://anonymous.4open.science/r/[anonymous]`            | the anonymised GitHub repository URL (see GITHUB_SETUP.md)             |
| `https://osf.io/XXXXX/` (in title page only, un-blinded)   | the project URL from step 1                                            |
| `https://github.com/USERNAME/chatgpt-learning-agency-2026` | the actual GitHub repository URL (see GITHUB_SETUP.md)                 |

The blinded manuscript and the title page deliberately use **different** URLs:

- **Manuscript_blinded_v3.docx** → only anonymised URLs.
- **Title_Page_v3.docx** → real (un-anonymised) URLs.

Editorial Manager will not show the title page to peer reviewers, so the
real URLs are safe in the title page.

## Anonymisation cross-check

Before submission, search the blinded manuscript for the following strings to
make sure no real identifying URLs leaked into the blinded file:

- `osf.io/AbCdE` (your real OSF node ID — must NOT appear)
- `github.com/USERNAME` (your real GitHub username — must NOT appear)
- Any author name, institution, or grant number

The anonymised URLs are safe in the blinded manuscript:

- `osf.io/[anonymous]` followed by a long random view-only token
- `anonymous.4open.science/r/[anonymous]` for the code repository

## After acceptance

When the journal accepts the manuscript:

1. Replace the anonymised URLs in the manuscript with the public OSF and
   GitHub URLs.
2. Make the OSF project public (it may already be public from step 1).
3. Tag a release on GitHub (e.g. `v1.0.0`) and link it to a Zenodo DOI for
   long-term archival.
4. Update the OSF project description with the final journal citation.
