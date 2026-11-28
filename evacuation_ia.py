import heapq
import time
import copy
 
# ==========================================================
# 1. CONVENTION & CARTE OFFICIELLE (Hajar)
# 0 = Libre (coût 1) | 1 = Mur | 2 = Sortie | 3 = Feu | 4 = Fumée (coût 5)
# ==========================================================
grille_scenario_1 = [
    [1, 1, 1, 1, 1, 2, 1, 1, 1, 1],
    [1, 0, 0, 1, 4, 4, 4, 0, 0, 1],
    [1, 0, 1, 1, 4, 3, 4, 1, 0, 1],
    [1, 0, 0, 0, 4, 4, 4, 1, 0, 1],
    [1, 1, 1, 0, 1, 3, 4, 1, 0, 1],
    [1, 0, 0, 0, 4, 4, 4, 0, 0, 2],
    [1, 0, 1, 1, 1, 1, 1, 1, 0, 1],
    [1, 0, 0, 0, 1, 0, 0, 0, 0, 1],
    [1, 0, 1, 0, 0, 0, 0, 0, 0, 1],
    [1, 1, 1, 1, 1, 1, 1, 1, 1, 1],
]

depart_1 = (8, 1)
sorties_1 = [(0, 5), (5, 9)]


# ==========================================================
# 2. RÈGLES LOGIQUES (SI feu ALORS fumée autour) & COÛTS
# ==========================================================
def appliquer_regles_fumee(grille):
    """Règle SI/ALORS : toute case libre (0) voisine d'un feu (3) devient fumée (4)."""
    g = copy.deepcopy(grille)
    lignes, cols = len(g), len(g[0])
    for r in range(lignes):
        for c in range(cols):
            if g[r][c] == 3:
                for dr in (-1, 0, 1):
                    for dc in (-1, 0, 1):
                        nr, nc = r + dr, c + dc
                        if 0 <= nr < lignes and 0 <= nc < cols and g[nr][nc] == 0:
                            g[nr][nc] = 4
    return g

def cout_case(valeur):
    if valeur == 4:
        return 5   # Zone de fumée : pénalité de danger
    return 1       # Case libre (0) ou sortie (2)

def voisins_valides(grille, pos):
    lignes, cols = len(grille), len(grille[0])
    r, c = pos
    resultat = []
    for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:  # Haut, Bas, Gauche, Droite
        nr, nc = r + dr, c + dc
        if 0 <= nr < lignes and 0 <= nc < cols:
            if grille[nr][nc] not in (1, 3):  # Ni mur (1), ni feu (3)
                resultat.append((nr, nc))
    return resultat


