# src/rules/preflop_rules.py
from src.data.card_definitions import POSITIONS

"""
Esta es nuestra Base de Conocimiento (Capítulo 2 del sílabo).
Ahora está separada de la lógica de decisión (Motor de Inferencia).
"""

# --- INICIO DE LA BASE DE CONOCIMIENTO (El "Qué") ---

# 1. Definición de la fuerza de las manos
HAND_STRENGTH_GROUPS = {
    'PREMIUM': {'AA', 'KK', 'QQ', 'AKs', 'AKo'},
    'STRONG': {'JJ', 'TT', '99', 'AQs', 'AQo'},
    'SPECULATIVE': {'88', '77', '66', '55', 'AJs', 'ATs', 'KQs', 'JTs'},
    'TRASH': {'72o', '83o', '94o', 'J2o', 'Q3o', 'K4o'}
}

# 2. Reglas de apertura por posición (si nadie ha apostado)
# Esto es una simplificación, podríamos usar rangos más detallados.
OPENING_POSITIONS = {
    'UTG': {'PREMIUM', 'STRONG'}, # Juega solo manos premium y fuertes
    'MP': {'PREMIUM', 'STRONG', 'SPECULATIVE'}, # Añade especulativas
    'CO': {'PREMIUM', 'STRONG', 'SPECULATIVE'},
    'BTN': {'PREMIUM', 'STRONG', 'SPECULATIVE'}, # En la práctica, BTN abre mucho más
    'SB': {'PREMIUM', 'STRONG', 'SPECULATIVE'}
}

# --- FIN DE LA BASE DE CONOCIMIENTO ---


# --- INICIO DEL MOTOR DE INFERENCIA (El "Cómo") ---

def _get_hand_group(hand_type: str) -> str:
    """Función auxiliar para clasificar la mano."""
    for group_name, hands_set in HAND_STRENGTH_GROUPS.items():
        if hand_type in hands_set:
            return group_name
    return 'DEFAULT' # Manos no clasificadas

def get_simple_recommendation(hand_type: str, position: str, actions_before: list) -> str:
    """
    Motor de Inferencia (v2) que aplica las reglas de la Base de Conocimiento.
    
    Args:
        hand_type (str): Ej. 'AKs', '72o', 'JJ'
        position (str): Ej. 'BTN', 'UTG'
        actions_before (list): Lista de acciones de jugadores anteriores
                               (Ej. ['FOLD', 'RAISE'])

    Returns:
        str: La acción recomendada (Ej. 'RAISE', 'FOLD')
    """
    
    hand_group = _get_hand_group(hand_type)

    # --- Regla 1: Reaccionar a acciones previas (RAISE) ---
    if 'RAISE' in actions_before:
        if hand_group == 'PREMIUM':
            return 'RAISE' # (3-Bet)
        elif hand_group == 'STRONG':
            return 'CALL'
        else:
            return 'FOLD'

    # --- Regla 2: Abrir la mano (si nadie ha subido) ---
    
    # Manejar las "manos basura" primero
    if hand_group == 'TRASH':
        # Caso especial: Estamos en la Ciega Grande (BB) y todos se retiran (FOLD)
        # o solo igualan (CALL). No podemos hacer FOLD, hacemos CHECK (que es un CALL a 0)
        is_unraised_pot_in_bb = (position == 'BB' and 'RAISE' not in actions_before)
        if is_unraised_pot_in_bb:
            return 'CALL' # (Equivalente a Check)
        else:
            return 'FOLD'

    # Consultamos nuestra regla de apertura por posición
    if position in OPENING_POSITIONS:
        allowed_groups = OPENING_POSITIONS[position]
        if hand_group in allowed_groups:
            return 'RAISE' # Abrir la mano
            
    # Regla por defecto si no cae en ninguna categoría
    # (Ej. mano 'DEFAULT' o en posición 'BB' sin raise previo)
    if position == 'BB' and 'RAISE' not in actions_before:
        return 'CALL' # (Check)
        
    return 'FOLD'

# --- FIN DEL MOTOR DE INFERENCIA ---