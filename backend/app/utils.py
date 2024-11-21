import re

def strip_diacritics(text: str) -> str:
    """
    Removes Arabic diacritical marks (Tashkeel) from a string.
    This is essential for diacritics-agnostic search.
    """
    # Regex to capture all Arabic diacritics
    arabic_diacritics = re.compile("""
                                 ّ    | # Shadda
                                 َ    | # Fatha
                                 ً    | # Tanwin Fath
                                 ُ    | # Damma
                                 ٌ    | # Tanwin Damm
                                 ِ    | # Kasra
                                 ٍ    | # Tanwin Kasr
                                 ْ    | # Sukun
                                 ـ     # Tatweel/Kashida
                             """, re.VERBOSE)
    return re.sub(arabic_diacritics, '', text)