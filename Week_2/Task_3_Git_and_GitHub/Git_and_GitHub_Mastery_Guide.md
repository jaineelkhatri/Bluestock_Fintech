# Git & GitHub Version Control Guide for FinTech Data Analysts
**Document Type:** Practical Engineering Guide  
**Author:** Data Analyst Intern | Bluestock Fintech  
**Target:** Data Analysts, BI Engineers & Quantitative Researchers  
**Date:** November 2026  

---

## 1. Introduction: Why Git Matters in Data Analytics

In enterprise FinTech environments like Bluestock, data analysis is rarely a solo, one-off exercise. Financial models, SQL transformation scripts, DAX measures, machine learning pipelines, and API extractors are continuously updated across teams.

**Git** is a distributed version control system (VCS) that tracks changes in source code over time.  
**GitHub** is a cloud-based hosting platform for Git repositories offering pull request code reviews, issue tracking, CI/CD automation (GitHub Actions), and team collaboration tools.

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                          THE FOUR GIT STAGES                                │
│                                                                             │
│  Working Directory       Staging Area          Local Repo       Remote Repo │
│   (Local Files)         (git add index)       (git commit)      (git push)  │
│                                                                             │
│   [ script.py ] ───────► [ Staged ] ─────────► [ Commit ] ─────► [ GitHub ] │
│         ▲                                                           │       │
│         └─────────────────────── git pull / clone ──────────────────┘       │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## 2. Core Git Terminology & Command Reference

### A. Repository (`repo`)
The central database storing all project files, history, and metadata.
* `git init`: Initializes a brand-new local Git repository in the current folder.
* `git clone <url>`: Downloads an existing remote repository with its entire commit history.

### B. Tracking & Committing Changes
* `git status`: Displays the current state of the working directory and staging area (untracked, modified, staged files).
* `git diff`: Shows exact line-by-line code differences between your working directory and the staging area.
* `git add <file>` or `git add .`: Stages files, preparing them to be packaged into a commit.
* `git commit -m "<semantic message>"`: Captures a point-in-time snapshot of staged changes with a descriptive message.

### C. Synchronizing with Remotes (GitHub)
* `git remote add origin <url>`: Links your local repository to a remote GitHub repository.
* `git push -u origin <branch>`: Uploads local branch commits to the remote GitHub repository.
* `git fetch`: Downloads recent commits and branches from the remote without modifying your working files.
* `git pull`: Downloads and merges changes from the remote tracking branch into your current local branch (`git fetch + git merge`).

### D. Branching & Merging
* `git branch`: Lists all local branches.
* `git branch <branch-name>`: Creates a new feature branch.
* `git checkout -b <branch-name>` or `git switch -c <branch-name>`: Creates and immediately switches to a new branch.
* `git merge <feature-branch>`: Merges changes from the specified branch into your currently active branch.

---

## 3. Collaborative Workflows: Pull Requests (PRs) & Code Reviews

In production FinTech engineering, direct commits to `main` are restricted. All code changes follow the **Feature Branch Workflow**:

```
      (main branch)  ──●─────────────●────────────────────────●──► (Production)
                        \                                    /
    (feature branch)     ●──────●──────● (Pull Request Review)
```

1. **Create Feature Branch:** `git checkout -b feature/week-2-financial-api`
2. **Develop & Commit:** Make atomic, tested changes.
3. **Push to GitHub:** `git push -u origin feature/week-2-financial-api`
4. **Open a Pull Request (PR):**
   - Provide a clear PR description detailing business context, changes made, and test evidence.
   - Attach screenshots or data previews.
5. **Peer Review & CI Checks:** Teammates review the code, check for SQL injection vulnerabilities or performance regressions, and approve.
6. **Merge to Main:** The branch is merged into `main` using **Squash & Merge** or standard merge commits.

---

## 4. Professional `.gitignore` Configuration for Data Analytics

To keep repositories clean, lightweight, and secure, certain temporary, environment-specific, or sensitive files must never be committed:

```gitignore
# Python & Bytecode
__pycache__/
*.py[cod]
*$py.class
*.pyd

# Jupyter Notebook Checkpoints
.ipynb_checkpoints/
*/.ipynb_checkpoints/*

# Virtual Environments
venv/
.venv/
env/

# Environment Variables & API Secrets (CRITICAL)
.env
*.env
credentials.json
secrets.yaml

# OS-Generated Files
.DS_Store
Thumbs.db
desktop.ini

# Large Cache & Temporary Assets
.mpl_cache/
*.tmp
*.log
```

---

## 5. Step-by-Step Guide: Pushing This Repository to Your GitHub Profile

Follow these commands in your PowerShell terminal to upload all Week 1 and Week 2 assignments to your personal GitHub account (`jaineelpavish`):

### Step 1: Create a New GitHub Repository
1. Log in to [GitHub](https://github.com).
2. Click **New Repository** (or visit `https://github.com/new`).
3. Repository Name: `bluestock-fintech-data-analytics-internship`
4. Description: `Data Analyst Internship Prerequisites: Stock Market Fundamentals, Financial Statement Analysis, REST APIs, System Architecture & FinTech Ecosystem at Bluestock.`
5. Visibility: **Public**
6. **Do NOT** initialize with a README, .gitignore, or license (we already have them configured locally).
7. Click **Create repository**.

### Step 2: Link Remote & Push Local Commits
In your PowerShell terminal at `c:\Users\Jaineel\OneDrive\Desktop\Bluestock_intern`:

```powershell
# 1. Verify Git status and branches
git status

# 2. Add your GitHub repository as the remote origin
git remote add origin https://github.com/jaineelpavish/bluestock-fintech-data-analytics-internship.git

# 3. Ensure your branch is named main
git branch -M main

# 4. Push all commits and tags to GitHub
git push -u origin main
```

---

## 6. Semantic Commit Messages Convention

Follow conventional commit formats to ensure your version history reads like a professional engineering changelog:

* `feat(<scope>): add new capability or dataset` (e.g., `feat(api): add REST API currency extraction pipeline`)
* `fix(<scope>): resolve a bug or data discrepancy` (e.g., `fix(dax): resolve quarterly divide-by-zero error`)
* `docs(<scope>): update documentation or diagrams` (e.g., `docs(readme): update master project index for week 2`)
* `refactor(<scope>): code cleanup with no logic change` (e.g., `refactor(etl): optimize pandas column mapping`)
