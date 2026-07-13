# 🐔 KazaAI: Bilingual Poultry Health Triage Engine

[![Flask](https://img.shields.io/badge/Flask-3.1-black?style=for-the-badge&logo=flask&logoColor=white)](https://flask.palletsprojects.com/)
[![Python](https://img.shields.io/badge/Python-3.12+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![Bilingual RAG](https://img.shields.io/badge/Bilingual_RAG-English_%7C_Hausa-10b981?style=for-the-badge)](https://github.com/me50/Mirah-003)
[![Tests](https://img.shields.io/badge/PyTest-100%25_Passing-3b82f6?style=for-the-badge&logo=pytest)](https://docs.pytest.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=for-the-badge)](https://opensource.org/licenses/MIT)

> **CS50x Final Project Showcase**  
> An ultra-low-latency, zero-dependency **Bilingual Veterinary Triage Web Application** engineered to deliver real-time diagnostic guidance to smallholder poultry farmers in Sub-Saharan Africa across 2G mobile networks.

---

## 💡 The Engineering Problem & Solution

In rural Nigeria and across West Africa, veterinary services are scarce and internet bandwidth is severely limited (often restricted to unreliable 2G edge networks). If a farmer notices sudden mortality or acute symptoms like "twisted necks" or "bloody diarrhea," waiting days for a veterinarian or loading heavy cloud-based LLM applications (which require high bandwidth and often hallucinate critical drug dosages) can result in total flock loss.

**KazaAI** solves this by implementing a **deterministic, offline-ready Retrieval-Augmented Generation (RAG) heuristic engine**. Built on lightweight **Flask** and **Vanilla JavaScript/CSS**, it executes symptom disambiguation and triage scoring locally in `<5 milliseconds` with zero external API dependencies or cloud inference costs.

---

## 🏗️ Core Architectural Design

```
+-------------------------------------------------------------------------------+
|                             KazaAI Triage Engine                              |
+-------------------------------------------------------------------------------+
|                                                                               |
|   +--------------------+     Form / JSON Payload     +--------------------+   |
|   |  Farmer Interface  | --------------------------> |  Flask WSGI Server |   |
|   |  (Vanilla JS/CSS)  | <-------------------------- |     (app.py)       |   |
|   +--------------------+     Formatted Cards         +--------------------+   |
|                                                                |              |
|                                                                v              |
|                                                      +--------------------+   |
|                                                      |  Triage & NLP Engine|   |
|                                                      |    (helpers.py)    |   |
|                                                      +--------------------+   |
|                                                                |              |
|                   +--------------------------------------------+              |
|                   |                                            |              |
|                   v                                            v              |
|      +------------------------+                   +------------------------+  |
|      | Particle NLP Language  |                   | Multi-Factor Heuristic |  |
|      | Detector (en / ha)     |                   | Disambiguation Engine  |  |
|      +------------------------+                   +------------------------+  |
|                                                                |              |
|                                                                v              |
|                                                   +------------------------+  |
|                                                   |  Verified Knowledge    |  |
|                                                   |  Base (17 Conditions)  |  |
|                                                   +------------------------+  |
+-------------------------------------------------------------------------------+
```

### 1. Bilingual Particle NLP Engine (`detect_language`)
Farmers in rural areas frequently explain conditions using natural dialect mixes. Rather than requiring users to manually click language toggles before getting emergency help, `helpers.py` calculates the frequency of high-probability Hausa grammatical particles and domain nouns (`na`, `da`, `ake`, `ne`, `zawo`, `kaji`, `hanci`). If the Hausa particle threshold meets `≥10%` of meaningful tokens, the response engine dynamically switches to **Hausa (`ha`)** diagnostic mode.

### 2. Multi-Factor RAG Disambiguation Engine (`get_bot_response`)
To eliminate medical hallucinations while maintaining high diagnostic precision, `helpers.py` processes clean token streams against `knowledge_base.json` through a strict word-boundary enforcement pipeline:
* **Stop-Word & Boundary Filtering:** Common stop words (`na`, `in`, `to`, `for`) are stripped from token matching arrays using exact regex word boundaries (`\bword\b`) to prevent cross-language substring false positives (e.g., preventing the Hausa particle `na` from colliding with the English word `internal`).
* **Symptom Weighting & Context Disambiguation:**
  * Exact condition name match: `+35 points`
  * Exact symptom phrase match: `+40 points`
  * Individual symptom token match: `+5 points`
  * Contextual disambiguation (`jini` [blood] + `zawo` [diarrhea] vs. `jini` + `tari` [coughing]): `+50 points`
* **Critical Emergency Multiplier:** When high-mortality indicators (`sudden death`, `dying`, `mutu`, `mace`) coincide with `CRITICAL` severity conditions (like *Newcastle Disease* or *Avian Influenza*), the engine multiplies total scores (`score *= 10`) and prepends high-priority visual warnings (`⚠️ ALERT` / `⚠️ GARGADI`).

### 3. Vetted 17-Condition Knowledge Base (`knowledge_base.json`)
The structured JSON database stores precise diagnostic signatures, clinical presentations, and treatment advisories verified against veterinary standards across English (`en`) and Hausa (`ha`) for:
* **Critical Viral Epidemics:** Newcastle Disease, Avian Influenza (Bird Flu), Gumboro Disease (IBD), Marek's Disease, Fowl Pox, Infectious Bronchitis.
* **Bacterial & Enteric Infections:** Coccidiosis, Fowl Cholera, Salmonellosis, Colibacillosis, Infectious Coryza, Mycoplasmosis.
* **Fungal & Parasitic Conditions:** Aspergillosis (Brooder Pneumonia), Internal Parasites (Worms).
* **Production & Husbandry Management:** Egg Drop Syndrome (EDS), Layer Nutrition & Feeding Management, Poultry Housing & Biosecurity Ventilation.

---

## 🛠️ Tech Stack & Directory Structure

* **Backend Framework:** Python 3.12+, Flask 3.1, Gunicorn WSGI Server.
* **Frontend UI:** HTML5, Vanilla CSS3 (Custom *Emerald & Gold* responsive design), Vanilla ES6 JavaScript (No bulky frontend frameworks or build steps).
* **Quality & Testing:** PyTest (`test_kazaai.py`) with automated end-to-end and unit test coverage.

```
cs50-final-project/
├── app.py                     # Main Flask server & REST API endpoints (/chat, /health)
├── helpers.py                 # Bilingual NLP language detector & heuristic scoring engine
├── knowledge_base.json        # 17-condition bilingual veterinary database
├── requirements.txt           # Minimal production dependencies (Flask, Gunicorn, PyTest)
├── Procfile                   # Production deployment entrypoint for cloud hosting
├── Dockerfile                 # Multi-stage container build definition
├── test_prompts.txt           # Verified bilingual test cases and benchmark queries
├── tests/
│   └── test_kazaai.py         # Automated PyTest suite verifying RAG precision & APIs
├── static/
│   ├── css/styles.css         # Responsive mobile-first CSS tokens and theme styles
│   └── js/script.js           # Stateless DOM manipulation & formatted card rendering
└── templates/
    ├── index.html             # Interactive web dashboard & quick topic selector
    └── layout.html            # Base Jinja2 layout header/footer template
```

---

## 🚀 Quickstart & Local Development

### Prerequisites
* Python 3.10 or higher installed locally.

### 1. Clone & Setup Virtual Environment
```bash
git clone https://github.com/me50/Mirah-003.git kazaai-poultry-chatbot
cd kazaai-poultry-chatbot

# Create and activate virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Run the Web Server Locally
```bash
python app.py
# Or run with Gunicorn production server:
gunicorn app:app --bind 0.0.0.0:5000 --workers 2
```
Access the application in your browser at `http://localhost:5000`.

### 3. Run Automated Tests
```bash
PYTHONPATH=. pytest -v tests/test_kazaai.py
```
You should observe 100% passing tests across all English/Hausa diagnostic prompts and API endpoints:
```text
tests/test_kazaai.py::test_knowledge_base_loading PASSED           [ 14%]
tests/test_kazaai.py::test_language_detection PASSED               [ 28%]
tests/test_kazaai.py::test_english_diagnostic_prompts PASSED       [ 42%]
tests/test_kazaai.py::test_hausa_diagnostic_prompts PASSED         [ 57%]
tests/test_kazaai.py::test_safety_and_domain_refusal PASSED        [ 71%]
tests/test_kazaai.py::test_flask_health_endpoint PASSED            [ 85%]
tests/test_kazaai.py::test_flask_chat_endpoint PASSED              [100%]
```

---

## 🐳 Docker Deployment

To launch KazaAI inside an isolated container:
```bash
# Build the Docker image
docker build -t kazaai-chatbot:latest .

# Run the container on port 5000
docker run -d -p 5000:5000 --name kazaai-app kazaai-chatbot:latest
```

---

## 📡 API Reference

### `POST /chat`
Accepts either JSON payloads or `multipart/form-data` from the web interface.

**Request Payload (JSON):**
```json
{
  "message": "My chickens have twisted necks and green diarrhea",
  "language": "auto"
}
```

**Response Payload (200 OK):**
```json
{
  "status": "success",
  "language": "en",
  "response": "⚠️ ALERT: DIAGNOSIS: Newcastle Disease\n\nSYMPTOMS: gasping, twisted neck, green diarrhea, sudden death\n\nADVICE: VACCINATE at Day 1 (eye drop) and Week 3-4 (LaSota in water). Isolate sick birds IMMEDIATELY. Call a veterinarian TODAY."
}
```

### `GET /health`
Used by CI/CD health checkers and container orchestrators.
```json
{
  "status": "ok",
  "service": "KazaAI Bilingual Poultry Triage Engine",
  "supported_languages": ["en", "ha"],
  "version": "1.0.0"
}
```

---

## 📄 License & Attribution
This repository is licensed under the **MIT License**.  
Originally developed by **Hafsat Abdulhamid** as a Final Project for **Harvard University's CS50x**.  
*Gemini* was leveraged during initial prototyping to format JSON disease taxonomy arrays and extract high-frequency Hausa particle datasets.
