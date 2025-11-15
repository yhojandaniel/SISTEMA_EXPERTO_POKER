# src/data/hand_rankings.py

"""
Define una clasificación estándar de las 169 manos de póker preflop,
ordenadas desde la más fuerte (Tier 1) hasta la más débil (Tier 8).
Esto es necesario para que el simulador pueda mapear un "rango de
apertura" (ej. 15%) a un conjunto específico de manos.
"""

# Esta es una clasificación comúnmente aceptada
HAND_T_TIERS = [
    # Tier 1: Manos "Premium" (1.8% of hands)
    ['AA', 'KK', 'QQ', 'AKs', 'AKo'], 
    
    # Tier 2: Manos "Muy Fuertes" (3.0% of hands)
    ['JJ', 'TT', 'AQs', 'AJs', 'KQs', 'AQo'],
    
    # Tier 3: Pares Medios y Ases Fuertes (5.3% of hands)
    ['99', '88', '77', 'ATs', 'KJs', 'QJs', 'JTs', 'AJo', 'KQo'],
    
    # Tier 4: Manos Especulativas (Broadway y Conectores Suited)
    ['66', '55', 'A9s', 'A8s', 'A7s', 'A6s', 'A5s', 'A4s', 'A3s', 'A2s', 
     'KTs', 'QTs', 'J9s', 'T9s', '98s', '87s', 'KTo', 'QTo'],
    
    # Tier 5: Pares Bajos y Gappers
    ['44', '33', '22', 'K9s', 'K8s', 'K7s', 'K6s', 'K5s', 'K4s', 'K3s', 'K2s', 
     'Q9s', 'J8s', 'T8s', '97s', '86s', '76s', '65s', 'AJo', 'KJo', 'QJo', 'JTo'],
    
    # Tier 6: Manos "Offsuit" Débiles
    ['A9o', 'A8o', 'K9o', 'Q9o', 'J9o', 'T9o', '98o', '87o', '76o', '65o'],
    
    # Tier 7: Manos Dominadas
    ['Q8s', 'Q7s', 'Q6s', 'Q5s', 'Q4s', 'Q3s', 'Q2s', 
     'J7s', 'J6s', 'J5s', 'J4s', 'J3s', 'J2s',
     'T7s', 'T6s', 'T5s', 'T4s', 'T3s', 'T2s',
     '96s', '95s', '94s', '93s', '92s',
     'A7o', 'A6o', 'A5o', 'A4o', 'A3o', 'A2o',
     'K8o', 'K7o', 'K6o', 'K5o', 'K4o', 'K3o', 'K2o'],
     
    # Tier 8: "Basura" (Trash)
    ['85s', '84s', '83s', '82s', '75s', '74s', '73s', '72s',
     '64s', '63s', '62s', '54s', '53s', '52s', '43s', '42s', '32s',
     'Q8o', 'Q7o', 'Q6o', 'Q5o', 'Q4o', 'Q3o', 'Q2o',
     'J8o', 'J7o', 'J6o', 'J5o', 'J4o', 'J3o', 'J2o',
     'T8o', 'T7o', 'T6o', 'T5o', 'T4o', 'T3o', 'T2o',
     '97o', '96o', '95o', '94o', '93o', '92o',
     '86o', '85o', '84o', '83o', '82o',
     '75o', '74o', '73o', '72o',
     '64o', '63o', '62o', '54o', '53o', '52o', '43o', '42o', '32o']
]

# Un diccionario para búsqueda rápida de la fuerza de una mano
_hand_strength_map = {}
_total_hands = 0
for i, tier in enumerate(HAND_T_TIERS):
    for hand in tier:
        # El "rank" es (8 - i), así que Tier 1 (índice 0) es Rango 8 (más fuerte)
        # y Tier 8 (índice 7) es Rango 1 (más débil)
        _hand_strength_map[hand] = (8 - i)
        _total_hands += 1

# Verificación de que tenemos las 169 manos
assert _total_hands == 169, f"Se esperaban 169 manos, se encontraron {_total_hands}"

def get_hand_strength_rank(hand: str) -> int:
    """Devuelve el rango de fuerza de una mano (8 = max, 1 = min)."""
    return _hand_strength_map.get(hand, 1) # Devuelve 1 (basura) si no se encuentra

def get_hands_for_range(percentage: float) -> set:
    """
    Devuelve un set de manos que caen dentro de un % de rango de apertura.
    Ej. 0.15 (15%) devolverá las manos más fuertes que
    suman aprox. el 15% del total.
    """
    hands_to_play = set()
    num_hands_to_play = int(_total_hands * percentage)
    
    count = 0
    for tier in HAND_T_TIERS:
        for hand in tier:
            if count >= num_hands_to_play:
                return hands_to_play
            hands_to_play.add(hand)
            count += 1
    return hands_to_play