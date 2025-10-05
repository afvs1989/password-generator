# -*- coding: utf-8 -*-
"""Funciones utilitarias transversales."""
import secrets

def secure_shuffle(items):
    """Baraja una lista in-place usando un generador cripto-seguro."""
    rng = secrets.SystemRandom()
    rng.shuffle(items)
    return items
