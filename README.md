# 🏛️ Enterprise LMMHA Master Ledger & Sanction Manager
## Complete Deployment Guide — Microsoft Windows

---

## PART C — Local Execution & Cloud Deployment Guide

> **Target:** A developer on Microsoft Windows using VS Code.  
> **Outcome:** App running locally, then published live on Streamlit Community Cloud.

---

## PHASE 1 — Project Setup in VS Code

### Step 1.1 — Install Prerequisites

Before starting, ensure you have the following installed:

| Tool | Download Link | Notes |
|------|--------------|-------|
| Python 3.10+ | https://www.python.org/downloads/ | ✅ Check "Add Python to PATH" |
| Git for Windows | https://git-scm.com/download/win | Use default settings |
| Visual Studio Code | https://code.visualstudio.com/ | Free IDE by Microsoft |

**Verify installations** (open PowerShell and run):
```powershell
python --version
git --version
code --version
```
All three commands should return version numbers without errors.

---

### Step 1.2 — Create the Project Folder

```powershell
# 1. Open PowerShell (press Win+X → "Windows Terminal" or "PowerShell")

# 2. Navigate to where you want your project (e.g., Desktop or Documents)
cd C:\Users\YourName\Documents

# 3. Create a new project folder
mkdir LMMHA_App

# 4. Enter the folder
cd LMMHA_App

# 5. Open the folder in VS Code immediately
code .
```

VS Code will open the `LMMHA_App` folder. You will do all remaining work here.

---

### Step 1.3 — Place the Application Files

Inside VS Code, create the two files in your project folder:

- `app.py` → Paste the complete application code (Part A)
- `requirements.txt` → Paste the dependencies (Part B)

Your folder structure should look like:
```
LMMHA_App/
├── app.py
└── requirements.txt
```

---

## PHASE 2 — Python Virtual Environment

> ⚠️ **Important:** A virtual environment isolates your project's dependencies
> from other Python projects on your machine. Always use one.

### Step 2.1 — Create the Virtual Environment

In VS Code, open a terminal: **Terminal → New Terminal** (or press `` Ctrl+` ``).

```powershell
# Create a virtual environment named 'venv' inside your project folder
python -m venv venv
```

This creates a `venv\` subfolder containing a private Python interpreter.

---

### Step 2.2 — Activate the Virtual Environment

**In PowerShell (recommended):**
```powershell
venv\Scripts\Activate.ps1
```

**If you get a "running scripts is disabled" error, run this first:**
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
# Type 'Y' and press Enter when prompted
# Then re-run the activation command above
```

**In Command Prompt (CMD) — alternative:**
```cmd
venv\Scripts\activate.bat
```

✅ **Success indicator:** Your prompt will change to show `(venv)` at the start:
```
(venv) PS C:\Users\YourName\Documents\LMMHA_App>
```

---

### Step 2.3 — Tell VS Code to Use This Virtual Environment

1. Press `Ctrl+Shift+P` to open the Command Palette
2. Type `Python: Select Interpreter`
3. Choose the option that shows `.\venv\Scripts\python.exe`

This ensures VS Code's IntelliSense uses your virtual environment.

---

## PHASE 3 — Install Dependencies

### Step 3.1 — Install from requirements.txt

With the virtual environment **activated**, run:

```powershell
pip install -r requirements.txt
```

This will download and install:
- `streamlit` — Web application framework
- `pandas` — Data manipulation engine
- `openpyxl` — Excel read/write support
- `pypdf` — PDF text extraction
- `python-docx` — Word document parsing

**Expected output:** You'll see a series of "Downloading..." and "Installing..." messages. This may take 2–4 minutes on first install.

---

### Step 3.2 — Verify Installation

```powershell
pip list
```

You should see all five packages (plus their sub-dependencies) listed.

---

## PHASE 4 — Run the App Locally

### Step 4.1 — Launch Streamlit

```powershell
streamlit run app.py
```

**Expected output:**
```
  You can now view your Streamlit app in your browser.

  Local URL:  http://localhost:8501
  Network URL: http://192.168.x.x:8501
```

Your **default browser** will open automatically at `http://localhost:8501`.

---

### Step 4.2 — Testing Checklist

Once the app is open, verify these features work correctly:

| Feature | How to Test |
|---------|------------|
| Default data loads | Tab 4 should show 130+ records immediately |
| Cascading dropdowns | Tab 1: Select a Major Head → Sub-Major dropdown updates |
| Keyword search | Tab 1: Type "hospital" → results filter live |
| Code allocation | Tab 2: Select Major/Sub-Major, type description, click Generate |
| Duplicate detection | Tab 2: Try allocating "Salaries" which already exists |
| CSV upload | Tab 3: Upload a CSV with the 6 required columns |
| Excel export | Tab 4: Click download button → .xlsx file downloads |
| Audit trail | Tab 5: Every action should appear here with timestamp |

---

### Step 4.3 — Stop the App

Press `Ctrl+C` in the terminal to stop the Streamlit server.

---

## PHASE 5 — Push to GitHub

### Step 5.1 — Create a .gitignore File

In your project folder, create a file named `.gitignore`:

```
# Virtual environment — never commit this
venv/

# Python cache
__pycache__/
*.pyc
*.pyo

# OS files
.DS_Store
Thumbs.db

# VS Code settings (optional: remove if you want to share settings)
.vscode/
```

---

### Step 5.2 — Initialize a Local Git Repository

```powershell
# Initialize Git in your project folder
git init

# Stage all project files
git add .

# Make your first commit
git commit -m "Initial commit: LMMHA Enterprise Ledger App v1.0"
```

---

### Step 5.3 — Create a Repository on GitHub

1. Open your browser and go to **https://github.com**
2. Sign in (or create a free account)
3. Click the **"+"** icon (top right) → **"New repository"**
4. Fill in:
   - **Repository name:** `lmmha-ledger-app` (or your preferred name)
   - **Description:** `Enterprise LMMHA Master Ledger & Sanction Manager`
   - **Visibility:** `Public` ← **Required** for free Streamlit Cloud deployment
   - ❌ Do NOT check "Initialize with README" (you already have local files)
5. Click **"Create repository"**

---

### Step 5.4 — Connect Local Repo to GitHub and Push

GitHub will show you commands after creating the repo. Run these in PowerShell:

```powershell
# Add your GitHub repo as the remote origin
# (Replace YOUR_USERNAME and YOUR_REPO_NAME with your actual values)
git remote add origin https://github.com/YOUR_USERNAME/lmmha-ledger-app.git

# Set main as default branch name
git branch -M main

# Push your code to GitHub
git push -u origin main
```

You will be prompted to enter your GitHub username and password (or Personal Access Token).

> **Note on Authentication:** GitHub no longer accepts account passwords for Git operations.
> Create a Personal Access Token:
> - GitHub → Settings → Developer Settings → Personal Access Tokens → Tokens (classic)
> - Generate new token → Select `repo` scope → Copy and use as your password

✅ **Verify:** Refresh your GitHub repository page — you should see `app.py` and `requirements.txt`.

---

## PHASE 6 — Deploy to Streamlit Community Cloud

### Step 6.1 — Create a Streamlit Community Cloud Account

1. Go to **https://share.streamlit.io**
2. Click **"Sign up"**
3. Choose **"Continue with GitHub"** → Authorize Streamlit
4. Complete your profile setup

---

### Step 6.2 — Deploy the Application

1. On the Streamlit Cloud dashboard, click **"New app"**
2. Fill in the deployment form:

   | Field | Value |
   |-------|-------|
   | **Repository** | `YOUR_USERNAME/lmmha-ledger-app` |
   | **Branch** | `main` |
   | **Main file path** | `app.py` |
   | **App URL** (optional) | `lmmha-ledger` (creates a custom subdomain) |

3. Click **"Deploy!"**

---

### Step 6.3 — Wait for Build

Streamlit Cloud will:
1. Clone your repository
2. Install packages from `requirements.txt` (takes ~2–4 minutes)
3. Start your `app.py`

You'll see a build log. Watch for any red error messages.

✅ **When complete**, you'll see a URL like:
```
https://YOUR_USERNAME-lmmha-ledger-app-app-xxxxxx.streamlit.app
```

This is your **live, publicly accessible application URL**. Share it with your users!

---

## PHASE 7 — Updating the Live App

Whenever you make changes to `app.py`:

```powershell
# 1. Make sure venv is active
venv\Scripts\Activate.ps1

# 2. Test locally first
streamlit run app.py

# 3. When satisfied, stage and commit
git add app.py
git commit -m "Update: describe your change here"

# 4. Push to GitHub
git push origin main
```

Streamlit Cloud detects the push and **automatically redeploys** within 1–2 minutes.

---

## TROUBLESHOOTING

### Common Issues & Fixes

| Problem | Solution |
|---------|---------|
| `'streamlit' is not recognized` | Ensure venv is activated: `venv\Scripts\Activate.ps1` |
| `ModuleNotFoundError: pypdf` | Run `pip install pypdf` with venv active |
| `Port 8501 is already in use` | Run `streamlit run app.py --server.port 8502` |
| Push rejected (non-fast-forward) | Run `git pull origin main --rebase` then push again |
| Streamlit Cloud build fails | Check the build log for the exact error; usually a missing package |
| `ExecutionPolicy` error | Run PowerShell **as Administrator** and set execution policy |
| Excel download doesn't work | Ensure `openpyxl` is installed: `pip install openpyxl` |

---

## FINAL PROJECT STRUCTURE

After completing all steps, your project folder contains:

```
LMMHA_App/
├── app.py              ← Main application (single-file)
├── requirements.txt    ← Python dependencies
├── .gitignore          ← Files excluded from Git
└── venv/               ← Virtual environment (NOT pushed to GitHub)
```

---

## QUICK REFERENCE — Daily Development Workflow

```powershell
# 1. Open project folder in terminal
cd C:\Users\YourName\Documents\LMMHA_App

# 2. Activate virtual environment
venv\Scripts\Activate.ps1

# 3. Run the app locally
streamlit run app.py

# 4. (After making changes) Deploy updates
git add .
git commit -m "Your change description"
git push origin main
```

---

*Guide prepared for: Enterprise LMMHA Master Ledger & Sanction Manager v2.0*  
*Compatible with: Python 3.10+, Windows 10/11, Streamlit 1.35+*
