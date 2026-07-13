"""Bilingual retrieval and diagnostic triage logic for KazaAI."""
import re
import json
import os
from typing import Optional, List, Dict, Any, Set

KB_PATH = os.path.join(os.path.dirname(__file__), "knowledge_base.json")
_KB_CACHE: Optional[List[Dict[str, Any]]] = None

STOP_WORDS: Set[str] = {
    "na", "da", "ake", "ne", "ce", "ya", "ina", "ba", "su", "mu", "za", "ta",
    "ka", "ki", "ku", "ko", "mai", "in", "the", "and", "or", "is", "of", "my",
    "have", "are", "for", "to", "with", "suna", "a", "an", "on", "at", "by", "cikin"
}


def load_kb() -> List[Dict[str, Any]]:
    """Loads and caches the structured poultry knowledge base."""
    global _KB_CACHE
    if _KB_CACHE is not None:
        return _KB_CACHE

    if os.path.exists(KB_PATH):
        try:
            with open(KB_PATH, "r", encoding="utf-8") as f:
                _KB_CACHE = json.load(f)
                return _KB_CACHE
        except Exception as e:
            print(f"Error loading knowledge base: {e}")
    return []


def detect_language(message: str) -> str:
    """Detects Hausa vs. English using common particle frequency scoring."""
    hausa_indicators = {
        "na", "da", "ake", "ne", "ce", "menene", "yaya", "ya", "ina", "ba", "su",
        "mu", "za", "ta", "ka", "ki", "ku", "ko", "ciwo", "kaji", "abinci",
        "daki", "kwai", "mutu", "mace", "annoba", "matsala", "hanya", "yadda",
        "wuri", "abin", "babu", "akwai", "sosai", "zawo", "tari", "hanci", "suna"
    }
    words = re.findall(r'\w+', message.lower())
    if not words:
        return "en"
    hausa_count = sum(1 for word in words if word in hausa_indicators)
    return "ha" if (hausa_count / len(words)) >= 0.1 else "en"


def get_bot_response(message: str, user_language_override: Optional[str] = None, db: Any = None) -> str:
    """
    RAG-style deterministic retrieval matching farmer symptoms to verified poultry conditions.
    Filters stop words and enforces word boundary matching to prevent cross-language false positives.
    Supports English ('en') and Hausa ('ha').
    """
    language = user_language_override if user_language_override in ["en", "ha"] else detect_language(message)
    message_lower = message.lower().strip()
    clean_message = re.sub(r'[^\w\s]', '', message_lower)
    words = clean_message.split()

    if not words:
        return "Please describe your bird's symptoms." if language == "en" else "Da fatan za a bayyana alamomin kajin ku."

    meaningful_words = [w for w in words if len(w) > 2 and w not in STOP_WORDS]
    kb = load_kb()
    best_match: Optional[Dict[str, Any]] = None
    max_score = 0

    has_blood = "jini" in clean_message or "blood" in clean_message
    has_diarrhea = "zawo" in clean_message or "diarrhea" in clean_message
    has_respiratory = any(w in clean_message for w in ["hanci", "haki", "tari", "majina", "nose", "gasping"])

    for entry in kb:
        score = 0
        severity = entry.get("severity", "MEDIUM")
        context = entry.get("context", "")

        # Exact Word Match on Condition Names
        name_en_words = set(re.findall(r'\w+', entry["names"].get("en", "").lower()))
        name_ha_words = set(re.findall(r'\w+', entry["names"].get("ha", "").lower()))
        if any(w in name_en_words or w in name_ha_words for w in meaningful_words):
            score += 35

        # Symptom Match with Word Boundary Enforcement
        symptoms_en = [s.lower() for s in entry["symptoms"].get("en", [])]
        symptoms_ha = [s.lower() for s in entry["symptoms"].get("ha", [])]
        all_symptoms = symptoms_en + symptoms_ha

        for word in meaningful_words:
            if any(re.search(r'\b' + re.escape(word) + r'\b', s) for s in all_symptoms):
                score += 5

        for sym in all_symptoms:
            if sym in clean_message:
                score += 40

        # Escalation Match
        esc_words = [e.lower() for e in entry.get("escalation_words", [])]
        for ew in esc_words:
            if ew in clean_message:
                score += 20

        # Context Disambiguation
        if has_blood:
            if context == "enteric_digestive" and has_diarrhea:
                score += 50
            elif context == "respiratory_systemic" and has_respiratory:
                score += 50

        # Critical Emergency Multiplier (specific to mortality or acute neurological signs)
        emergency_terms = {"die", "dying", "death", "dead", "mortality", "mutu", "mace", "annoba", "matsala", "twisted", "karkacewar"}
        if any(term in clean_message for term in emergency_terms) and severity == "CRITICAL":
            score *= 10

        if score > max_score:
            max_score = score
            best_match = entry

    # Domain Refusal Check
    poultry_keywords = {
        "chicken", "bird", "kaza", "tsuntsu", "kaji", "kwai", "egg", "chick",
        "poultry", "farm", "kiwo", "dabbobi", "disease", "treatment", "medicine",
        "magani", "layer", "broiler", "coop", "feeding", "housing", "ventilation"
    }
    has_poultry_context = any(word in clean_message for word in poultry_keywords)
    non_poultry_triggers = {"joke", "president", "weather", "music", "movie", "sport", "football", "politics", "who are you"}
    is_off_topic = any(trigger in clean_message for trigger in non_poultry_triggers)

    if is_off_topic or (max_score < 20 and not has_poultry_context):
        if language == "en":
            return "I am a KazaAI poultry expert. I only respond to poultry health and disease questions."
        else:
            return "Ni kwararre ne na KazaAI kan tsuntsaye. Ina amsa tambayoyi kan lafiyar kaji kawai."

    if max_score >= 20 and best_match:
        lang_key = language
        name = best_match["names"].get(lang_key, best_match["names"]["en"])
        advice = best_match["advice"].get(lang_key, best_match["advice"]["en"])
        syms = best_match["symptoms"].get(lang_key, best_match["symptoms"]["en"])

        if lang_key == "en":
            res = f"DIAGNOSIS: {name}\n\nSYMPTOMS: {', '.join(syms[:4])}\n\nADVICE: {advice}"
        else:
            res = f"GANO CUTAR: {name}\n\nALAMOMI: {', '.join(syms[:4])}\n\nSHAWARA: {advice}"

        res = re.sub(r'\*\*', '', res)
        if best_match.get("severity") == "CRITICAL":
            res = ("⚠️ ALERT: " if lang_key == "en" else "⚠️ GARGADI: ") + res
        return res

    if language == "en":
        return "I am a KazaAI poultry expert. I only respond to poultry health and disease questions."
    else:
        return "Ni kwararre ne na KazaAI kan tsuntsaye. Ina amsa tambayoyi kan lafiyar kaji kawai."
