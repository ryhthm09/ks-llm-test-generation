# kS-LLM: AI-Driven Test Case Generation for C Programs

**kS-LLM** is an automated test generation framework that uses a Large Language Model (Google Gemini) to generate diverse test inputs for C programs and evaluate their effectiveness using coverage metrics from `gcov`.

---

## 🚀 What This Project Does

- Reads a C program from `Programs/`
- Uses AI to generate meaningful test input vectors (including edge cases)
- Executes generated tests automatically
- Collects coverage using `gcov`
- Stores detailed per-iteration reports in `Report/`

---

## 🔍 Why This Helps

Manual test writing and random fuzzing can miss edge cases. This project demonstrates an AI-assisted loop where generated inputs are validated through real execution and coverage data.

---

## ✅ Key Features

- AI-powered test-generation using Google Gemini
- Edge cases, boundary values, and diverse input exploration
- Caching for unique generated test vectors
- Automated run harness (`try.sh`) for compile, run, and coverage
- `gcov` line and branch coverage analysis
- Iteration-level progress reporting

---

## 📁 Project Structure

- `cache.py` — Main Python driver for generation + execution
- `Programs/` — C programs to test
- `TestCases/` — Generated test inputs and harness output
- `Report/` — Coverage and run reports
- `try.sh` — Bash harness for compile + test execution + coverage

---

## 🧭 Prerequisites

- Python 3.9+
- `gcc`, `gcov`
- Bash shell (Linux/macOS/WSL on Windows)
- Google Gemini API access

---

## ⚙️ Installation

1. Install Python dependency:
   ```bash
   pip install google-generativeai
   ```
2. Set your Gemini API key:
   - Windows (PowerShell):
     ```powershell
     setx API_KEY "YOUR_GEMINI_KEY"
     ```
   - Linux/macOS:
     ```bash
     export API_KEY="YOUR_GEMINI_KEY"
     ```

---

## ▶️ Quick Start

1. Put the C file in `Programs/` (example: `pals2-B10-cil.c`).
2. Run the driver:
   ```bash
   python cache.py
   ```
3. Enter the file name when prompted.
4. Generated tests and coverage reports appear in `TestCases/` and `Report/`.

---

## 🧪 How the Test Harness Works

`try.sh` performs:

1. Compile the target C program with coverage flags
2. Execute all generated input test files
3. Run `gcov` to produce coverage stats
4. Save output and coverage to report files

---

## 📌 Output Locations

- Generated test data: `TestCases/<program_name>_testcases/`
- Coverage report: `Report/<program_name>report.txt`

---

## 🔁 Example Workflow

1. Add C program to `Programs/`
2. Run `python cache.py`
3. AI generates test vectors
4. Auto-run tests and coverage
5. Review report and repeat improvements

---

## 💡 Future Improvements

- Add language support beyond C
- CI/CD integration
- Combine LLM generation with fuzzing frameworks
- Use coverage feedback to optimize prompt generation

---

## 🧑‍💻 Author

**Anand Sharma**  
M.Tech – Computer Science and Information Security, NIT Warangal
