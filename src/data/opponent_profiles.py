# src/data/opponent_profiles.py

"""
Define los perfiles de rivales (Fase 2) de forma más avanzada.
Ahora incluimos rangos de "3-bet" y "call"
para crear un dataset de mayor calidad.
"""

# 1. TAG (Tight-Aggressive)
TAG_PROFILE = {
    'style': 'TAG',
    # Juega pocas manos
    'open_range': { 
        'UTG': 0.15, 'MP': 0.18, 'CO': 0.25, 'BTN': 0.45, 'SB': 0.35
    },
    # Responde agresivamente (3-bet) con un rango fuerte
    '3bet_range': {
        'vs_utg': 0.05, # Rango de 3-bet del 5% vs UTG
        'vs_mp': 0.06,
        'vs_co': 0.07,
        'vs_btn': 0.08
    },
    # Paga (call) muy poco, prefiere subir o retirarse
    'call_range_vs_open': 0.05 # Rango de "cold call"
}

# 2. LAG (Loose-Aggressive)
LAG_PROFILE = {
    'style': 'LAG',
    # Juega muchas manos
    'open_range': {
        'UTG': 0.25, 'MP': 0.30, 'CO': 0.40, 'BTN': 0.60, 'SB': 0.50
    },
    # Responde muy agresivamente (3-bet) con un rango amplio
    '3bet_range': {
        'vs_utg': 0.10,
        'vs_mp': 0.12,
        'vs_co': 0.14,
        'vs_btn': 0.16
    },
    # Paga (call) poco, prefiere subir
    'call_range_vs_open': 0.06
}

# 3. TP (Tight-Passive)
TP_PROFILE = {
    'style': 'TP',
    # Juega pocas manos
    'open_range': {
        'UTG': 0.10, 'MP': 0.15, 'CO': 0.22, 'BTN': 0.40, 'SB': 0.30
    },
    # Casi nunca hace 3-bet
    '3bet_range': {
        'vs_utg': 0.01, # Solo con AA/KK
        'vs_mp': 0.02,
        'vs_co': 0.02,
        'vs_btn': 0.03
    },
    # Prefiere pagar (call) con un rango amplio (relativo a su juego)
    'call_range_vs_open': 0.10
}

# 4. LP (Loose-Passive)
LP_PROFILE = {
    'style': 'LP',
    # Juega muchas manos
    'open_range': {
        'UTG': 0.20, 'MP': 0.28, 'CO': 0.38, 'BTN': 0.55, 'SB': 0.45
    },
    # Casi nunca hace 3-bet
    '3bet_range': {
        'vs_utg': 0.02,
        'vs_mp': 0.02,
        'vs_co': 0.03,
        'vs_btn': 0.04
    },
    # Su acción principal es pagar (call)
    'call_range_vs_open': 0.20 # Paga con el 20% de las manos
}

ALL_PROFILES = [TAG_PROFILE, LAG_PROFILE, TP_PROFILE, LP_PROFILE]