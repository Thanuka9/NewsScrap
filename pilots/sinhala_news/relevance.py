"""Small, auditable Sinhala relevance baseline for editorial review."""

import re
import unicodedata


SIGNALS = {
    "banking": ("බැංකු", "මහ බැංකුව", "CBSL", "central bank", "banking", "bank of ceylon"),
    "supervision": ("බැංකු අධීක්ෂණ", "මූල්‍ය රෙගුලාසි", "මුදල් විශුද්ධිකරණ", "තැන්පතු රක්ෂණ", "සුරැකුම්පත් හා විනිමය කොමිෂන්", "prudential", "money laundering"),
    "credit": ("ණය පොලී", "ණය සහන", "ණය ප්‍රතිව්‍යුහගත", "අක්‍රීය ණය", "ණය අයකර", "ණය ශ්‍රේණිගත", "credit rating", "non-performing loans"),
    "institutions": ("ලංකා බැංකුව", "මහජන බැංකුව", "ජාතික ඉතිරි කිරීමේ බැංකුව", "සම්පත් බැංකුව", "කොමර්ෂල් බැංකුව", "හැටන් නැෂනල් බැංකුව", "DFCC", "HNB", "NDB", "Seylan", "LOLC", "sampath bank"),
    "monetary_policy": ("මුදල් ප්‍රතිපත්ති", "පොලී අනුපාත", "විදේශ සංචිත", "විදේශ විනිමය", "ජාත්‍යන්තර මූල්‍ය අරමුදල", "IMF", "policy rate", "foreign reserves"),
    "markets": ("කොළඹ කොටස් හුවමාරුව", "ණයකර", "භාණ්ඩාගාර බිල්පත්", "භාණ්ඩාගාර බැඳුම්කර", "ප්‍රාග්ධන ප්‍රමාණවත්", "debenture", "treasury bond"),
    "financial_services": ("මූල්‍ය සමාග", "ක්ෂුද්‍ර මූල්‍ය", "ඩිජිටල් ගෙවීම්", "තැන්පතු", "බැංකු වංචා", "leasing", "finance company"),
    # 11 Dec 2026: six of the first seven shadow misses were insurance stories (cover, crop
    # compensation by the insurance board, insurer awards). Measured on the 8-11 Dec labels.
    "insurance": ("රක්ෂණ", "insurance", "takaful", "තකාෆුල්"),
    # 12 Dec 2026, editor: capture fintech and cyber events as well. Mirrors the English
    # PAYMENTS_FINTECH and CYBER_RISK categories (config/intelligence/taxonomy.yaml).
    "fintech": ("ෆින්ටෙක්", "මූල්‍ය තාක්ෂණ", "ඩිජිටල් බැංකු", "ඩිජිටල් ගෙවීම", "ඩිජිටල් මුදල්", "QR ගෙවීම",
                "ජංගම ගෙවීම", "ඩිජිටල් පසුම්බි", "මාර්ගගත ගෙවීම", "ඔන්ලයින් ගෙවීම", "කාඩ්පත් ගෙවීම", "ගෙවීම් පද්ධති",
                "ක්‍රිප්ටෝ", "බිට්කොයින්", "fintech", "lankaqr", "lanka qr", "lankapay", "govpay", "crypto", "bitcoin",
                "cbdc", "digital banking", "digital payment", "mobile payment", "e-wallet"),
    "cyber": ("සයිබර්", "දත්ත කාන්දු", "දත්ත උල්ලංඝන", "හැක් කර", "හැකර්", "ෆිෂිං", "රැන්සම්වෙයාර්", "අනිෂ්ට මෘදුකාංග",
              "ව්‍යාජ වෙබ් අඩවි", "මාර්ගගත වංචා", "ඔන්ලයින් වංචා", "OTP", "CERT", "SLCERT", "cyber", "ransomware",
              "phishing", "malware", "data breach", "hacked", "hackers"),
}

# Sinhala terms that must begin a word. "රක්ෂණ" (insurance) is also the end of "ආරක්ෂණ"
# (security, protection), which as a plain substring flagged 18 unrelated stories on 8-11 Dec.
WORD_START = {"රක්ෂණ"}
SINHALA_LETTER = "\u0d80-\u0dff"

# A cyber story counts only with a financial link: another signal group, or one of these words
# (payment, finance, fraud, account, card, bank). Editor, 9 Dec 2026: government cyber-capacity news
# without a bank, payment or fraud angle stays out of the English brief too.
CONTEXT_REQUIRED = {"cyber": ("ගෙවීම", "මූල්‍ය", "වංචා", "ගිණුම", "කාඩ්පත", "bank", "banks", "payment", "fraud", "scam", "account")}


def terms_sha256() -> str:
    """Fingerprint of the term rules, recorded with each shadow day (they changed on 11 and 12 Dec 2026)."""
    import hashlib
    import json
    raw = json.dumps({"signals": SIGNALS, "word_start": sorted(WORD_START), "context_required": CONTEXT_REQUIRED},
                     ensure_ascii=False, sort_keys=True)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def normalize(text: str) -> str:
    text = unicodedata.normalize("NFC", text).replace("\u200d", "").replace("\u200c", "")
    return " ".join(text.casefold().split())


def script_language(text: str) -> str:
    sinhala = latin = other = 0
    for letter in text:
        if not letter.isalpha():
            continue
        if "\u0d80" <= letter <= "\u0dff":
            sinhala += 1
        elif unicodedata.name(letter, "").startswith("LATIN "):
            latin += 1
        else:
            other += 1
    if sinhala < 5:
        return "latin_or_unknown" if latin else "other_or_unknown"
    return "mixed" if (latin + other) / (sinhala + latin + other) >= 0.15 else "sinhala"


def term_found(term: str, text: str) -> bool:
    needle = normalize(term)
    if needle.isascii():
        return bool(re.search(rf"(?<![a-z0-9]){re.escape(needle)}(?![a-z0-9])", text))
    if term in WORD_START:
        return bool(re.search(rf"(?<![{SINHALA_LETTER}]){re.escape(needle)}", text))
    return needle in text


def matched_terms(title: str, body: str) -> dict[str, list[str]]:
    text = normalize(f"{title}\n{body}")
    signals = {}
    for group, terms in SIGNALS.items():
        hits = [term for term in terms if term_found(term, text)]
        if hits:
            signals[group] = hits
    for group, context in CONTEXT_REQUIRED.items():
        others = set(signals) - {group}
        if group in signals and not others and not any(term_found(word, text) for word in context):
            del signals[group]
    return signals
