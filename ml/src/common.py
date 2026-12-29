from pathlib import Path
import re
ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT/'ml/data/raw'
PROCESSED = ROOT/'ml/data/processed'
ART = ROOT/'backend/artifacts'
DATA = ROOT/'backend/data'
REPORT = ROOT/'ml/reports'
CROPS = ('wheat','rice','cotton')
CHEMICAL_TERMS = ['urea','dap','glyphosate','imidacloprid','chlorpyrifos','carbendazim','mancozeb','neem','acephate','pendimethalin']
def normalize(text):
    return ' '.join(str(text).casefold().split())
def question_key(text):
    return re.sub(r'[^a-z0-9]+',' ',normalize(text)).strip()
def redact(text):
    text = re.sub(r'\b(?:\+?91[ -]?)?[6-9]\d(?:[ -]?\d){8}\b','[redacted]',str(text))
    text = re.sub(r'\b[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}\b','[redacted]',text)
    text = re.sub(r'\b(?:mr\.?|mrs\.?|shri|smt\.?|farmer named|name is)\s+[A-Za-z]+(?:\s+[A-Za-z]+)?','[redacted]',text,flags=re.I)
    return ' '.join(text.split())

def safe_display_question(text):
    """Suppress dose-bearing historic queries in UI/index, including source-text advice fragments."""
    if re.search(r'\b\d+(?:\.\d+)?\s*(?:ml|millilit(?:er|re)s?|gm|g|grams?|kg|kilograms?|lit(?:er|re)s?|ltr|l)\b',str(text),re.I):
        return '[Historical question withheld: dose or quantity appears in the source text.]'
    return text
