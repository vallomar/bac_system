import re

COLUMN_PATTERNS = {
    "student_id": [
        "nodoss", "numero", "number", "id", "matricule", "code"
    ],
    "name_fr": [
        "nom_fr", "nom", "name_fr", "full_name_fr", "nom et prenom"
    ],
    "name_ar": [
        "nom_ar", "الاسم", "الاسم الكامل", "name_ar"
    ],
    "score": [
        "my bac", "moy bac", "moyenne", "score", "resultat", "note", "mark", "average"
    ],
    "decision": [
        "decision", "result", "status", "admission"
    ],
    "wilaya_fr": [
        "wilaya_fr", "wilaya", "state", "region"
    ],
    "wilaya_ar": [
        "wilaya_ar", "الولاية"
    ],
    "school": [
        "etablissement", "school", "lycee", "ecole", "institution"
    ],
    "series": [
        "serie", "filiere", "type", "section", "branch"
    ],
    "birth_date": [
        "datn", "date naissance", "birth", "birth_date", "dob"
    ],
    "birth_place_fr": [
        "lieun_fr", "birth_place", "place_fr"
    ],
    "birth_place_ar": [
        "lieunn_a", "place_ar"
    ],
}

def clean_col_name(col):
    col = str(col).strip().lower()
    col = col.replace("_", " ")
    col = re.sub(r"\s+", " ", col)
    return col

def detect_columns(columns):
    detected = {}
    cleaned = {col: clean_col_name(col) for col in columns}

    for canonical_name, patterns in COLUMN_PATTERNS.items():
        for original_col, cleaned_col in cleaned.items():
            if any(pat in cleaned_col for pat in patterns):
                detected[canonical_name] = original_col
                break

    return detected