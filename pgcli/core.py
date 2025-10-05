# -*- coding: utf-8 -*-
"""Núcleo de generación y evaluación de contraseñas."""
from typing import List, Tuple
import secrets
import string
from .config import AMBIGUOUS, DEFAULT_SYMBOLS, COMMON_WEAK
from .utils import secure_shuffle

def build_charset(use_lower: bool, use_upper: bool, use_digits: bool, use_symbols: bool,
                  exclude_ambiguous: bool, extra_symbols: str = "") -> str:
    chars = ""
    if use_lower: chars += string.ascii_lowercase
    if use_upper: chars += string.ascii_uppercase
    if use_digits: chars += string.digits
    if use_symbols: chars += DEFAULT_SYMBOLS + (extra_symbols or "")
    if exclude_ambiguous:
        chars = "".join(ch for ch in chars if ch not in AMBIGUOUS)
    # deduplicar manteniendo orden
    seen = set()
    out = []
    for c in chars:
        if c not in seen:
            seen.add(c)
            out.append(c)
    return "".join(out)

def ensure_each_class(selected_classes: List[str], exclude_ambiguous: bool) -> List[str]:
    pools = []
    import string
    for cls in selected_classes:
        if cls == "lower":
            pools.append(string.ascii_lowercase)
        elif cls == "upper":
            pools.append(string.ascii_uppercase)
        elif cls == "digits":
            pools.append(string.digits)
        elif cls == "symbols":
            pools.append(DEFAULT_SYMBOLS)
    if exclude_ambiguous:
        pools = ["".join(ch for ch in p if ch not in AMBIGUOUS) for p in pools]
    return [secrets.choice(p) for p in pools if p]

def generate_password(length: int, use_lower=True, use_upper=True, use_digits=True, use_symbols=True,
                      exclude_ambiguous=True, extra_symbols="") -> str:
    if length < 4:
        raise ValueError("La longitud mínima recomendada es 4.")
    if not (use_lower or use_upper or use_digits or use_symbols):
        raise ValueError("Debe elegir al menos una clase de caracteres.")
    charset = build_charset(use_lower, use_upper, use_digits, use_symbols, exclude_ambiguous, extra_symbols)
    if not charset:
        raise ValueError("El conjunto de caracteres quedó vacío tras exclusiones.")
    selected = []
    if use_lower: selected.append("lower")
    if use_upper: selected.append("upper")
    if use_digits: selected.append("digits")
    if use_symbols: selected.append("symbols")
    pwd_chars = ensure_each_class(selected, exclude_ambiguous)
    if length < len(pwd_chars):
        raise ValueError(f"La longitud ({length}) es menor que el número de clases seleccionadas ({len(pwd_chars)}).")
    for _ in range(length - len(pwd_chars)):
        pwd_chars.append(secrets.choice(charset))
    secure_shuffle(pwd_chars)
    return "".join(pwd_chars)

def estimate_charset_size(pw: str) -> int:
    import string
    size = 0
    if any(c.islower() for c in pw): size += 26
    if any(c.isupper() for c in pw): size += 26
    if any(c.isdigit() for c in pw): size += 10
    if any(c in DEFAULT_SYMBOLS for c in pw): size += len(set(DEFAULT_SYMBOLS))
    other_symbols = set([c for c in pw if not c.isalnum() and c not in DEFAULT_SYMBOLS])
    size += len(other_symbols)
    return size

def entropy_bits(password: str, charset_size: int) -> float:
    # Entropía aproximada suponiendo independencia: L * log2(|S|)
    # Usamos bit_length como aproximación rápida a log2 entero del tamaño.
    return len(password) * (charset_size).bit_length() if charset_size > 0 else 0.0

def strength_label(bits: float) -> str:
    if bits < 40: return "Muy débil"
    if bits < 60: return "Débil"
    if bits < 80: return "Aceptable"
    if bits < 100: return "Fuerte"
    return "Muy fuerte"

def assess_password(pw: str):
    warnings = []
    if pw.lower() in COMMON_WEAK:
        warnings.append("Coincide con contraseñas comunes.")
    if len(pw) < 8:
        warnings.append("Longitud menor a 8 caracteres.")
    if pw.isalpha() or pw.isdigit():
        warnings.append("Usa solo letras o solo dígitos; añade variedad.")
    charset_est = estimate_charset_size(pw)
    bits = entropy_bits(pw, charset_est)
    label = strength_label(bits)
    return bits, label, warnings
