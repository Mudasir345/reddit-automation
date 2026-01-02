# Reddit Automation Bot

Reddit Automation Bot ek CLI-based automation system hai jo Selenium browser automation, session management, aur AI-generated content ka use karke Reddit ke liye warmup, posting, aur commenting workflows handle karta hai.

## Features

- **Simple CLI main menu** (`main.py`)
  - Option 1: Reddit warmup only
  - Option 2: Combined Gmail + Reddit login
  - Option 3: Phase 2 – AI-based posting & commenting
  - Option 4: Exit
- **Reddit warmup system**
  - Multiple Reddit accounts par warmup activities run karta hai
  - Limits, timing, aur health rules `AccountLimits`, `TimingSettings`, `WarmupSchedules` ke through configurable hain
- **Combined Gmail + Reddit login flow**
  - Stored account list se email select karne ka CLI flow
  - Selenium browser ke through Gmail aur Reddit par manual-but-guided login
  - Sessions save / load karke future runs me auto login try karta hai
- **Phase 2: AI Posting & Commenting**
  - Safe/target subreddits ko choose karke posts aur comments generate karta hai
  - AI model (OpenAI) se content generate karne ke liye `Phase2Settings` configuration
  - Per-account, per-day limits, success-rate tracking, aur error handling rules
- **Configurable behavior** (`reddit_bot/config/settings.py`)
  - Bot info, logging config, timing, limits, warmup schedules
  - Reddit / Gmail specific URLs & behavior
  - Phase 2 ke liye AI model config (model name, max tokens, temperature, etc.)
- **Logging & diagnostics**
  - Logs directory auto-create hota hai
  - Console + file logging (UTF‑8 compatible on Windows)
  - Multiple `test_*.py` and `verify_*.py` scripts for diagnosing issues, workflow verification, aur regression checks

## Project Structure (High Level)

Project root (ye repo aap GitHub par push karenge):

- **`main.py`**
  - Entry point – `MainBotController` aur CLI menu yahin se run hota hai.
- **`requirements.txt`**
  - Bot ko run karne ke liye required Python packages.
- **`.env`** (gitignored)
  - Secrets/config values ke liye use hota hai (jaise API keys, account data, vs.).
  - Ye file kabhi GitHub par commit nahi karni.
- **`reddit_bot/`** – main package
  - **`config/`**
    - `settings.py`: saare Bot / Proxy / Timing / Limits / Warmup / Reddit / Gmail / Phase2 settings.
  - **`accounts/`**
    - Simple combined account management (Gmail + Reddit credentials & status).
  - **`reddit_accounts/`**
    - Reddit-specific account warmup / management logic.
  - **`login/`**
    - `LoginManager`, `RedditLoginManager`, sessions save/load, login verification etc.
  - **`phase2_activities/`**
    - Posting & commenting activities (AI content ko Reddit par post/comment karne ke workflows).
  - **`ai_content/`**
    - AI-based content generation (OpenAI integration ke around helpers / prompts, etc.).
  - **`browser_setup/`**
    - Selenium / Chrome browser setup, anti-detection options, timeouts.
  - **`human_behavior/`**
    - Human-like behavior simulation (delays, scrolling, pauses, etc.).
  - **`data_storage/`**
    - Local storage / data handling helpers (accounts/data/logs ke liye simple storage abstraction, agar use ho).
  - **`sessions/`**
    - Browser / login sessions ke persisted data (cookies etc.) store karne ke liye folder.

Root me multiple **test / verify scripts** bhi hain, jaise `test_phase2_integration.py`, `test_prompt*_*.py`, `verify_*` etc., jo phased workflows aur bugfixes ko validate karne ke liye use ho sakte hain.

## Requirements

- **Python**: 3.10+ recommended
- **OS**: Windows supported (logging & console UTF‑8 handling specially consider ki gayi hai)
- **Google Chrome** installed
- **PIP packages** (from `requirements.txt`):
  - `selenium`
  - `undetected-chromedriver`
  - `requests`
  - `beautifulsoup4`
  - `fake-useragent`
  - `pyautogui`
  - `python-dotenv`
  - `schedule`
  - `pymongo`
  - `pandas`
  - `numpy`
  - `Pillow`
  - `colorama`

## Setup (Local Development)

1. **Repo clone karein**

   ```bash
   git clone <your-github-repo-url>
   cd "Reddit Automation"
   ```

2. **Virtual environment create karein (recommended)**

   ```bash
   python -m venv venv
   venv\Scripts\activate  # Windows
   ```

3. **Dependencies install karein**

   ```bash
   pip install -r requirements.txt
   ```

4. **Environment/config setup**

   - Root me `.env` file already use ho rahi hai (gitignore me listed hai).
   - Is file me aap:
     - OpenAI / AI provider ki API key
     - Kisi bhi external service ke credentials / secrets
     - Internal config overrides
     store kar sakte hain.
   - **IMPORTANT**: `.env` ko kabhi GitHub par commit na karein.

5. **Chrome / WebDriver**

   - Project Selenium + (optionally) undetected-chromedriver use karta hai.
   - Normally, latest Chrome install + compatible driver enough hai.
   - Agar driver location manual set karne ki zarurat ho to `browser_setup` related modules ya Selenium docs follow karein.

## Running the Bot

Project ka main entry point `main.py` hai.

```bash
python main.py
```

Run hone ke baad aapko CLI menu milega:

1. **Reddit Warmup Only**
   - Sirf Reddit warmup flow run karega – multiple accounts ke liye human-like browsing / interactions.

2. **Combined Gmail + Reddit Login**
   - Existing combined accounts list se account select karte hain.
   - Browser open hota hai, aap manual Gmail login complete karte hain.
   - Phir Reddit par login / signup manually complete karte hain.
   - Bot sessions verify + save karta hai taa ke future me auto-load ho sake.

3. **Phase 2: AI Posting & Commenting**
   - Wo accounts select karta hai jinke Gmail + Reddit sessions already healthy hain.
   - Aap target subreddit(s) choose karte hain.
   - Bot AI se content generate karwata hai aur controlled limits ke saath posts/comments run karta hai.

4. **Exit**
   - CLI se safely exit.

## Configuration Overview (`reddit_bot/config/settings.py`)

- **`BotSettings`**
  - Bot name, version, author, debug mode, logging level, logs/data/config directories.
- **`ProxySettings`**
  - Proxy usage enable/disable, rotation, timeout, file paths, rotation rules.
- **`TimingSettings`**
  - General min/max action delays, login/browsing/reading/scrolling timing windows, natural pause patterns.
- **`AccountLimits`**
  - Daily posts/comments/upvotes limits, session durations, cooldowns, health score rules.
- **`WarmupSchedules`**
  - Beginner → intermediate → advanced → mature warmup stages, daily schedule templates, activity weights.
- **`RedditSettings`**
  - Reddit URLs, default subreddits, content interaction caps, username/password generation rules.
- **`GmailSettings`**
  - Gmail URLs, warmup search categories, session duration, email check frequency.
- **`Phase2Settings`**
  - AI model config, content length ranges, content types/styles, posting/commenting limits, target/safe/avoid subreddits, success rate thresholds, moderation keywords.

In classes ko modify karke aap bot ka behavior change kar sakte hain (zyada conservative ya aggressive, different subreddits, etc.).

## Notes & Best Practices

- **Respect Reddit ToS**
  - Ye tool sirf educational / personal testing purpose ke liye use karein.
  - Reddit ke rules, rate limits, aur community guidelines ka hamesha khayal rakhein.
- **Account Safety**
  - Warmup schedules aur limits intentionally conservative rakhe gaye hain – inko reckless values par set karne se accounts risk me aa sakte hain.
- **Secrets Handling**
  - Credentials & API keys hamesha `.env` ya secure secret store me rakhein.
  - `.env` aur kisi bhi raw credential file ko `.gitignore` me ensure karein.
- **GitHub par push karte waqt**
  - Confirm karein ke:
    - `.env` aur sessions/data related folders commit nahi ho rahe.
    - Sirf code, configs (without secrets), aur documentation push ho rahi hai.

## How to Push This Project to GitHub (Short Guide)

1. **Local git init karein (agar nahi kia)**

   ```bash
   git init
   ```

2. **Remote set karein**

   ```bash
   git remote add origin <your-github-repo-url>
   ```

3. **Files add + commit karein**

   ```bash
   git add .
   git commit -m "Initial Reddit Automation Bot setup"
   ```

4. **Push karein**

   ```bash
   git push -u origin main  # ya jo bhi aapka default branch naam hai
   ```

Is README ko aap apni exact workflow ke mutabiq further customize bhi kar sakte hain (jaise specific scripts ka detailed usage, test scripts ka explanation, etc.).
