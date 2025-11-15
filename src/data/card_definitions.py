# src/data/card_definitions.py

# Definición de palos y rangos
SUITS = ['c', 'd', 'h', 's'] # Clubs, Diamonds, Hearts, Spades
RANKS = ['2', '3', '4', '5', '6', '7', '8', '9', 'T', 'J', 'Q', 'K', 'A']

# Mapeo de rangos a valores numéricos
RANK_TO_VALUE = {rank: i for i, rank in enumerate(RANKS)}
VALUE_TO_RANK = {i: rank for i, rank in enumerate(RANKS)}

# Posiciones comunes en una mesa de 6-max (la más popular)
# 0: SB (Small Blind), 1: BB (Big Blind), 2: UTG (Under The Gun), 
# 3: MP (Middle Position), 4: CO (Cutoff), 5: BTN (Button/Dealer)
POSITIONS = ['SB', 'BB', 'UTG', 'MP', 'CO', 'BTN']
POSITION_TO_INDEX = {pos: i for i, pos in enumerate(POSITIONS)}

# Acciones posibles
ACTIONS = ['FOLD', 'CALL', 'RAISE']

def get_hand_type(card1: str, card2: str) -> str:
    """
    Determina el tipo de mano preflop (ej. 'AKs', 'AKo', 'QQ').
    Es la clave para mapear a la matriz de 13x13.
    
    Args:
        card1 (str): Ej. 'As' (Ace of Spades)
        card2 (str): Ej. 'Kh' (King of Hearts)
    """
    rank1 = card1[0]
    suit1 = card1[1]
    rank2 = card2[0]
    suit2 = card2[1]

    # Obtenemos los valores numéricos para ordenarlos
    val1 = RANK_TO_VALUE[rank1]
    val2 = RANK_TO_VALUE[rank2]

    # Ordenamos de la carta más alta a la más baja
    if val1 < val2:
        rank1, rank2 = rank2, rank1
        val1, val2 = val2, val1

    if val1 == val2:
        # Es un par (Ej. 'AA', 'KK')
        return f"{rank1}{rank2}"
    elif suit1 == suit2:
        # Es 'suited' (mismo palo)
        return f"{rank1}{rank2}s"
    else:
        # Es 'offsuit' (diferente palo)
        return f"{rank1}{rank2}o"
    
def get_all_hand_types() -> list[str]:
    """
    Genera una lista de todos los 169 tipos de manos preflop únicos.
    ('AA', 'AKs', 'AKo', ... '22')
    """
    hands = []
    # Invertimos RANKS para que 'A' esté primero
    ordered_ranks = sorted(RANKS, key=lambda r: RANK_TO_VALUE[r], reverse=True)
    
    for r1_idx, rank1 in enumerate(ordered_ranks):
        for r2_idx, rank2 in enumerate(ordered_ranks):
            
            if r1_idx == r2_idx:
                # Par (Ej. 'AA')
                hand_text = f"{rank1}{rank2}"
            elif r1_idx < r2_idx:
                # Suited (Ej. 'AKs')
                hand_text = f"{rank2}{rank1}s"
            else:
                # Offsuit (Ej. 'KJo')
                hand_text = f"{rank2}{rank1}o"
            hands.append(hand_text)
            
    return hands