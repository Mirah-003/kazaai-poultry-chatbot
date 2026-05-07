import re
import json
import os

# New Knowledge Base Path (Portable)
KB_PATH = os.path.join(os.path.dirname(__file__), "knowledge_base.json")

_KB_CACHE = None

def load_kb():
    """Loads the new structured knowledge base."""
    global _KB_CACHE
    if _KB_CACHE is not None:
        return _KB_CACHE

    if os.path.exists(KB_PATH):
        try:
            with open(KB_PATH, "r", encoding="utf-8") as f:
                _KB_CACHE = json.load(f)
                return _KB_CACHE
        except Exception as e:
            print(f"Error loading KB: {e}")
    return []

def detect_language(message):
    """Detects Hausa or English based on common particles."""
    hausa_indicators = [
        "na", "da", "ake", "ne", "ce", "menene", "yaya", "ya", "ina", "ba", "su",
        "mu", "za", "ta", "ka", "ki", "ku", "ko", "ciwo", "kaji", "abinci",
        "daki", "kwai", "mutu", "mace", "annoba", "matsala", "hanya", "yadda",
        "wuri", "abin", "babu", "akwai", "sosai"
    ]
    words = re.findall(r'\w+', message.lower())
    if not words: return "en"
    hausa_count = sum(1 for word in words if word in hausa_indicators)
    return "ha" if (hausa_count / len(words)) >= 0.1 else "en"

def get_bot_response(message, user_language_override, db):
    """
    RAG-style retrieval tailored for the new disease-centric knowledge base.
    Focuses on symptom matching and professional escalation.
    """
    language = detect_language(message)
    message_lower = message.lower().strip()
    clean_message = re.sub(r'[^\w\s]', '', message_lower)
    words = clean_message.split()

    if not words:
        return "Please describe your bird's symptoms." if language == "en" else "Da fatan za a bayyana alamomin kajin ku."

    # 1. Search Logic First
    kb = load_kb()
    best_match, max_score = None, 0

    # HAUSA CONTEXT DISAMBIGUATION (Special fix for 'jini')
    is_hausa = language == "ha"
    has_blood = "jini" in clean_message or "blood" in clean_message
    has_diarrhea = "zawo" in clean_message or "diarrhea" in clean_message
    has_respiratory = any(w in clean_message for w in ["hanci", "haki", "tari", "majina", "nose", "gasping"])

    for entry in kb:
        score = 0
        severity = entry.get("severity", "MEDIUM")
        context = entry.get("context", "")

        # Name Match
        name_en = entry["names"].get("en", "").lower()
        name_ha = entry["names"].get("ha", "").lower()
        if any(w in name_en or w in name_ha for w in words):
            score += 35 # Boosted name match

        # Symptom Match
        symptoms_en = [s.lower() for s in entry["symptoms"].get("en", [])]
        symptoms_ha = [s.lower() for s in entry["symptoms"].get("ha", [])]
        all_symptoms = symptoms_en + symptoms_ha

        for word in words:
            if any(word in s for s in all_symptoms):
                score += 5

        for sym in all_symptoms:
            if sym in clean_message:
                score += 40

        # Escalation Match
        esc_words = [e.lower() for e in entry.get("escalation_words", [])]
        for ew in esc_words:
            if ew in clean_message:
                score += 20

        # CONTEXT IDENTIFIER: Disambiguate 'jini'
        if has_blood:
            if context == "enteric_digestive" and has_diarrhea:
                score += 50
            elif context == "respiratory_systemic" and has_respiratory:
                score += 50

        # Emergency Boost
        emergency_terms = ["die", "dying", "death", "dead", "mortality", "mutu", "mace", "annoba", "matsala", "haki", "twisted"]
        if any(term in clean_message for term in emergency_terms) and severity == "CRITICAL":
            score *= 10

        if score > max_score:
            max_score, best_match = score, entry

    # 2. Domain Refusal (If no match found)
    poultry_keywords = ["chicken", "bird", "kaza", "tsuntsu", "kaji", "kwai", "egg", "chick", "poultry", "farm", "kiwo", "dabbobi", "disease", "treatment", "medicine", "magani"]
    has_poultry_context = any(word in clean_message for word in poultry_keywords)
    non_poultry_triggers = ["joke", "president", "weather", "music", "movie", "sport", "football", "politics", "who are you"]
    is_off_topic = any(trigger in clean_message for trigger in non_poultry_triggers)

    # If it's explicitly off-topic OR has low score AND no context keywords
    if is_off_topic or (max_score < 20 and not has_poultry_context):
        if language == "en":
            return "I am a KazaAI poultry expert. I only respond to poultry health and disease questions."
        else:
            return "Ni kwararre ne na KazaAI kan tsuntsaye. Ina amsa tambayoyi kan lafiyar kaji kawai."

    # 3. Final Result
    if max_score >= 20:
        lang_key = language
        name = best_match["names"].get(lang_key, best_match["names"]["en"])
        advice = best_match["advice"].get(lang_key, best_match["advice"]["en"])
        syms = best_match["symptoms"].get(lang_key, best_match["symptoms"]["en"])

        res = f"DIAGNOSIS: {name}\n\nSYMPTOMS: {', '.join(syms[:4])}\n\nADVICE: {advice}" if lang_key == "en" else f"GANO CUTAR: {name}\n\nALAMOMI: {', '.join(syms[:4])}\n\nSHAWARA: {advice}"
        res = re.sub(r'\*\*', '', res)

        if best_match.get("severity") == "CRITICAL":
            res = "⚠️ ALERT: " + res if lang_key == "en" else "⚠️ GARGADI: " + res
        return res

    # Final Fallback
    if language == "en":
        return "I am a KazaAI poultry expert. I only respond to poultry health and disease questions."
    else:
        return "Ni kwararre ne na KazaAI kan tsuntsaye. Ina amsa tambayoyi kan lafiyar kaji kawai."
