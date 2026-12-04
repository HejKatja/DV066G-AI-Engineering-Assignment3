# Assignment 3 — Group 14
### AI Report Classifier - IDE Coding Agent Integration

**Contents**
1. [Project Overview: AI4SE vs. SE4AI](#1-project-overview-ai4se-vs-se4ai)
2. [Environment & Setup](#2-environment--setup)
3. [Experimental Workflow & Prompts Used](#3-experimental-workflow--prompts-used)
4. [Results & Key Observations](#4-results--key-observations)
5. [Final Reflection](#5-final-reflection)

---

## 1. Project Overview: AI4SE vs. SE4AI

This project explores the practical difference between two roles of AI in software development:

- **AI4SE (AI for Software Engineering):** Using a locally running Ollama (`qwen3.5:4b`) coding agent integrated directly into PyCharm to plan, create files, write Python code, and execute scripts.
- **SE4AI (Software Engineering for AI):** Building a Python application (`classify_reports.py`) that embeds a local LLM (`qwen3.5:4b`) as a runtime component to read `.txt` user reports, classify each one as a **Bug**, **Question**, or **Feature Request**, and save the results to `reports/results.csv`.

Rather than judging code perfection, this experiment focuses on how well a local LLM integrates into an IDE workflow, where it breaks down, and what human oversight is required.

---

## 2. Environment & Setup

### Tools & Versions Used
- **Operating System:** Windows 11
- **Programming Language:** Python 3.15.2
- **IDE:** PyCharm 2026.3.0.2
- **IDE Integration:** Ollama local model provider via the PyCharm plugin **OllamAssist**
- **Ollama Models:**
  - `qwen3.5:4b` (primary coding agent & runtime classifier)
  - `llama3.1:latest` (tested for comparison)
  - `qwen2.5-coder:latest` (tested for comparison)

### How to Install & Connect Ollama to PyCharm

1. **Install Ollama:** Download and install Ollama from [ollama.com](https://ollama.com) and verify it is running locally:
   ```bash
   ollama --version
   ```
2. **Pull Local Models:** Download the open-source models via terminal:
   ```bash
   ollama pull qwen3.5:4b
   ollama list
   ```
3. **Install the Python SDK in PyCharm:** Create a Python project with a virtual environment and install the official Ollama library:
   ```bash
   pip install ollama
   ```
4. **Install & Enable OllamAssist in PyCharm:** Open `File → Settings → Plugins → Marketplace`, search for **OllamAssist**, install it, and make sure the plugin is enabled.
5. **Activate Agent Mode in OllamAssist:** Click the small robot/Android icon next to the model name to turn on Agent mode. This enables the `qwen3.5:4b` agent to create and write files inside the IDE.

**PyCharm workspace with OllamAssist active and Agent mode on**

![PyCharm workspace with OllamAssist](screenshots/1.png)

--------

## 3. Experimental Workflow & Prompts Used

Early attempts to build the entire application in a single prompt failed repeatedly because the local agent had **no conversation memory**, **struggled to reliably create files in the IDE**, and broke down on complex multi-file instructions. To make the workflow manageable, dividing the project into **three standalone steps** was the only viable option.

### Step 1 — Testing Agent Capabilities (File Creation & Terminal Execution)

To choose the right model for OllamAssist before building the classifier, we tested whether the local agent could interact with the PyCharm workspace, create files, follow Python instructions, and run Python code. In the end, the best choice was `qwen3.5:4b` because it is lightweight and able to create files in Agent mode, despite lacking conversation memory.

**Prompt 1:**

Several prompts were tested, and this one achieved the highest rate of success. It tests an agent's ability to write code, create and manage files, and write a short report. We tested it across multiple models, specifically `qwen3.5:4b`, `llama3.1:latest`, and `qwen2.5-coder:latest`.

```text
Before we start a project, I want to test your coding and file creation capabilities.
Please perform this small test:
1. Create a folder called agent_test.
2. Inside it, create a Python file called hello.py.
3. Write a Python program that prints: "Hello Bea! My AI coding agent works. Group14!".
4. Create another file called notes.txt explaining what you created.
5. Run the Python program using the terminal.
6. Show me the files you created and the terminal output.
Do not just give me code in the chat. I want you to create the actual files in my workspace.
Tell me if you encounter any limitations or problems.
```

**Prompt 1 in OllamAssist:**

![Sending Prompt 1 to OllamAssist](screenshots/2prompt1.png)

**Result after Prompt 1:**

![Workspace result after Prompt 1](screenshots/3.png)

---

### Step 2 — Generating Sample User Reports

Next, we asked the agent to create a realistic test dataset of 10 unlabeled reports so the classifier could later be evaluated fairly. One challenge here was preventing the agent from revealing the category inside the text or filenames. It took multiple attempts, but adding an explicit rule against labeling produced usable test files.

**Prompt 2:**
```text
Please perform the following task:
1. Create a folder called "reports" in my current workspace.
2. Generate exactly 10 user reports, make them short and realistic.
3. Save each report as a separate .txt file inside the reports folder.
4. Give each file a unique filename, such as report_001.txt.
5. The reports should contain a realistic mixture of:
  - Bugs and technical problems.
  - Questions about using an application.
  - Requests for new features.
IMPORTANT:
- Do not label or reveal the category in any way, not in the filenames nor in the file itself.
```

**Prompt 2 in OllamAssist:**

![Sending Prompt 2 to OllamAssist](screenshots/4prompt2.png)

**Result after Prompt 2:**

![Generated reports folder after Prompt 2](screenshots/5.png)

---

### Step 3 — Building the Python Classifier (`classify_reports.py`)

Step 3 was originally divided into two sub-steps: first asking the agent to present a project plan before writing any code so we could spot missing pieces and approve the design. That plan-first approach worked better with models/setups that retained context (such as llama3.1), though it was slow and time-consuming. Finally, we gave `qwen3.5:4b` a simplified, direct prompt to build a single Python script that reads the reports, calls `qwen3.5:4b` through the `ollama` library, and outputs a CSV file.

**Prompt 3:**

This last step was the most difficult and had the highest failure rate of all three steps. Our original goal was a more advanced script that could append newly added reports to `results.csv` without overwriting previous entries, but the agent completely failed to understand and implement that requirement. Simplifying the prompt to read and classify all reports on each run became necessary. Another frequent failure involved file placement: because the agent could not actually inspect the IDE project structure, it often placed `classify_reports.py` several levels deep inside a `src/` directory, causing the script to fail when looking for the `reports/` folder. Specifying the exact location directly under the workspace finally produced working results in some runs.

```text
Create a Python file called classify_reports.py direct under my workspace.

The classify_reports.py should:
1. Read all .txt files in the reports folder.
2. Use the Ollama Python library with model "qwen3.5:4b" to classify each report as Bug, Question, or Feature Request.
3. Save the results (filename, category) to reports as results.csv
```

**Prompt 3 in OllamAssist:**

![Sending Prompt 3 to OllamAssist](screenshots/6prompt3.png)

**Result after Prompt 3:**

![Generated classify_reports.py and results.csv after Prompt 3](screenshots/7.png)

---

## 4. Results & Key Observations

### What Worked
- Breaking the project into **three small, self-contained steps** eventually produced the `reports/` test dataset and a runnable `classify_reports.py` script that reads `.txt` files, queries `qwen3.5:4b` via Ollama, and writes `reports/results.csv`.
- **Unexpected "helpful hallucination":** In one trial, the agent anticipated our next step before we even asked for it and generated working code covering **both Step 2 and Step 3 in a single response**.

### Major Limitations & Failure Modes Observed (AI4SE)

1. **No True IDE Awareness & Hallucinated File Creation:**
   - The local Ollama agent could not reliably inspect the PyCharm workspace state.
   - It frequently hallucinated having IDE access and confidently reported that it had created files on disk when no files were actually created.
2. **Lack of Conversation Memory (Stateless Interaction):**
   - Our PyCharm OllamAssist setup had no working memory across turns.
   - When we tried a "plan first, approve before coding" workflow, replying *"approve"* failed because the agent had no idea what plan was being approved.
   - **Memory & hallucination test:** As a sanity check, we repeatedly asked the agent *"What did I ask you?"* Every single time, instead of saying it did not remember, the model confidently hallucinated a completely different made-up prompt.
3. **Model Behavior Differences (`llama3.1`, `qwen2.5-coder`, and `qwen3.5:4b`):**
   - When testing `llama3.1`, it ignored our Python context and wrote **all of its answers in Java**. Switching to `qwen3.5:4b` followed Python instructions much better and handled file creation more reliably, though it still required tight constraints.
4. **High First-Try Failure Rate:**
   - Across our trials, **nearly every prompt failed on the first attempt** either missing requirements, generating wrong files or nested `src/` paths, failing at runtime, or containing subtle logic bugs (such as loading existing CSV rows into memory but forgetting to skip them when appending).
5. **Prompt Simplicity & Formatting Sensitivity:**
   - Complex, all-in-one prompts consistently failed.
   - Prompt wording mattered heavily: shorter, direct instructions with fewer special symbols (such as excessive quotation marks `"` or slashes `/`) worked noticeably better than densely formatted specifications.

### Runtime AI Behavior Observations (SE4AI)

- **Non-Deterministic Outputs Across Runs:** Even after `classify_reports.py` was built and running cleanly, executing the script multiple times on the **exact same 10 reports** produced **different classification results** across runs.
- This highlighted the core SE4AI challenge: wrapping an LLM inside working Python code is not enough on its own—without strict output constraints (such as `temperature=0`, JSON schemas, and repeatable test suites), a software component backed by an LLM behaves unpredictably compared to traditional deterministic code.

---

## 5. Final Reflection

**Hallucination was the single biggest challenge throughout this assignment.** Whether claiming files existed on disk when nothing had been written, inventing fake previous prompts during our memory tests, or generating code in the wrong language, the local agent rarely admitted uncertainty—instead presenting incorrect outputs with complete confidence. Ironically, in one trial that hallucination turned into pure luck when the agent jumped ahead and generated working code for both the requested step and the next step together.

**Local computer hardware mattered just as much as the prompt itself.** Running LLMs locally meant our machine's CPU, RAM, and GPU capacity directly limited which models were practical to use, how long each response took, and how often complex requests timed out or degraded, forcing us to favor smaller models like `qwen3.5:4b` and shorter prompts.

Integrating a small local LLM into PyCharm demonstrated both the promise and the friction of **AI4SE**. On the positive side, keeping everything local with Ollama provided full privacy and showed that small open-source models can still scaffold useful scripts when guided in tiny steps. On the downside, stateless chat history, hallucinated IDE file edits, wrong-language outputs (`llama3.1` outputting Java), and frequent first-attempt errors meant the human developer still had to verify every file, design the step-by-step workflow, and debug the logic manually.

At the same time, running `classify_reports.py` revealed the separate **SE4AI** dimension: even once the code runs without errors, the embedded model's non-deterministic classifications mean traditional software engineering practices, versioning prompts, enforcing schemas, and checking outputs, remain essential.

Finally, even though the agent frequently struggled to understand prompts and was prone to hallucinations, its ability to write actual code has clearly improved. In several cases, it generated Python code at a level of complexity that was difficult to follow at first glance, yet it still ran and worked. This leaves a clear takeaway for AI-assisted development: the challenge is no longer only whether a local AI can produce working code, but whether developers can reliably guide, verify, and understand the code it generates.