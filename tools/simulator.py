# tools/simulator.py
import random
import pandas as pd
import os
import sys
from collections import defaultdict

# Añadir la carpeta raíz al path
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(project_root)

try:
    from src.data.opponent_profiles import ALL_PROFILES
    from src.data.card_definitions import get_all_hand_types, POSITIONS
    from src.data.hand_rankings import get_hands_for_range
    import config
except ImportError as e:
    print(f"Error: No se pudieron importar los módulos. {e}")
    sys.exit(1)

# --- CONFIGURACIÓN DEL SIMULADOR ---
SAMPLES_PER_PROFILE = 10000
TOTAL_SAMPLES = SAMPLES_PER_PROFILE * len(ALL_PROFILES) # 40,000
HANDS_PER_SESSION = 200 # Aumentamos la muestra para reducir el ruido

# Las características que ahora calcularemos
FEATURES = [
    'utg_open_freq', 'mp_open_freq', 'co_open_freq', 'btn_open_freq', 'sb_open_freq',
    'utg_3bet_freq', 'mp_3bet_freq', 'co_3bet_freq', 'btn_3bet_freq', 'sb_3bet_freq', 'bb_3bet_freq',
    'utg_call_vs_open_freq', 'mp_call_vs_open_freq', 'co_call_vs_open_freq', 'btn_call_vs_open_freq', 'sb_call_vs_open_freq', 'bb_call_vs_open_freq'
]
# Total: 5 + 6 + 6 = 17 características (muy cerca de las 18 del informe)

def get_profile_ranges(profile: dict) -> dict:
    """Pre-calcula los sets de manos para un perfil."""
    ranges = {
        'open': {},
        '3bet': {},
        'call': get_hands_for_range(profile['call_range_vs_open'])
    }
    for pos, perc in profile['open_range'].items():
        ranges['open'][pos] = get_hands_for_range(perc)
    
    for vs_pos, perc in profile['3bet_range'].items():
        ranges['3bet'][vs_pos] = get_hands_for_range(perc)
    
    return ranges

def generate_session_stats(profile: dict, num_hands: int) -> dict:
    """Simula una sesión de N manos para un perfil y calcula sus estadísticas."""
    
    # Pre-calcular los rangos de manos para este perfil
    player_ranges = get_profile_ranges(profile)
    
    # Los "oponentes" en la mesa usarán un perfil promedio
    avg_profile = {
        'open_range': {'UTG': 0.2, 'MP': 0.25, 'CO': 0.3, 'BTN': 0.5, 'SB': 0.4},
        'call_range_vs_open': 0.1,
        '3bet_range': {'vs_utg': 0.05, 'vs_mp': 0.06, 'vs_co': 0.07, 'vs_btn': 0.08}
    }
    avg_ranges = get_profile_ranges(avg_profile)
    
    # Contadores de estadísticas (oportunidades y acciones)
    stats_opp = defaultdict(int) # Oportunidades
    stats_act = defaultdict(int) # Acciones
    
    all_hands = get_all_hand_types()
    pos_order = ['UTG', 'MP', 'CO', 'BTN', 'SB', 'BB']
    
    for _ in range(num_hands):
        # 1. Asignar una mano y posición al AZAR a nuestro jugador
        player_pos = random.choice(pos_order)
        player_hand = random.choice(all_hands)
        
        # 2. Simular el "estado" de la mesa
        # 0 = sin acción, 1 = call, 2 = raise
        action_before_player = 0
        opener_pos = None
        
        # Simular las acciones ANTES del jugador
        for pos in pos_order:
            if pos == player_pos:
                break # Es el turno de nuestro jugador
            
            # Un oponente está actuando
            opp_hand = random.choice(all_hands)
            
            if action_before_player == 0: # Nadie ha abierto
                if opp_hand in avg_ranges['open'][pos]:
                    action_before_player = 2 # El oponente abre (RAISE)
                    opener_pos = pos
                # else: El oponente foldea
            elif action_before_player == 2: # Ya hay un open
                # El oponente puede hacer 3-bet, call, o fold
                pass # (Simplificación: asumimos que solo foldean)

        # 3. ¡Turno del Jugador! Registrar oportunidad y decidir acción.
        pos_key = player_pos.lower() # ej. 'utg'
        
        if action_before_player == 0:
            # OPORTUNIDAD DE ABRIR (Open)
            if player_pos != 'BB': # BB no puede abrir
                stats_opp[f"{pos_key}_open_freq"] += 1
                if player_hand in player_ranges['open'][player_pos]:
                    stats_act[f"{pos_key}_open_freq"] += 1
                    
        elif action_before_player == 2:
            # OPORTUNIDAD DE DEFENDER (vs un Open)
            # El oponente en 'opener_pos' subió
            vs_pos_key = f"vs_{opener_pos.lower()}" # ej. 'vs_utg'
            
            if vs_pos_key in player_ranges['3bet']:
                # OPORTUNIDAD DE 3-BET
                stats_opp[f"{pos_key}_3bet_freq"] += 1
                if player_hand in player_ranges['3bet'][vs_pos_key]:
                    stats_act[f"{pos_key}_3bet_freq"] += 1
                else:
                    # Si no hacemos 3-bet, ¿hacemos call?
                    # OPORTUNIDAD DE CALL
                    stats_opp[f"{pos_key}_call_vs_open_freq"] += 1
                    if player_hand in player_ranges['call']:
                        stats_act[f"{pos_key}_call_vs_open_freq"] += 1
                    # else: FOLD

    # 4. Calcular las frecuencias finales
    final_features = {'style': profile['style']}
    for feat_name in FEATURES:
        if stats_opp[feat_name] > 0:
            freq = stats_act[feat_name] / stats_opp[feat_name]
        else:
            freq = 0.0 # No tuvo oportunidad
        final_features[feat_name] = freq

    return final_features

# --- SCRIPT PRINCIPAL ---
def create_dataset():
    print("--- Iniciando Generación de Dataset Avanzado (Fase 2) ---")
    print(f"Generando {TOTAL_SAMPLES} muestras...")
    
    all_data = []
    
    for i in range(TOTAL_SAMPLES):
        profile = random.choice(ALL_PROFILES)
        session_stats = generate_session_stats(profile, HANDS_PER_SESSION)
        all_data.append(session_stats)
        
        if (i + 1) % 5000 == 0:
            print(f"Muestras generadas: {i+1} / {TOTAL_SAMPLES}...")
            
    df = pd.DataFrame(all_data)
    
    output_path = os.path.join(project_root, 'data', 'opponent_data_advanced.csv')
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    df.to_csv(output_path, index=False)
    
    print("\n--- ¡Generación de Dataset Avanzado Completa! ---")
    print(f"Archivo guardado en: {output_path}")
    print("\nResumen del dataset:")
    print(df.head())
    print("\nConteo por estilo:")
    print(df['style'].value_counts())

if __name__ == "__main__":
    create_dataset()