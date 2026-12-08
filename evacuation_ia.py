import heapq
import time
import copy
from collections import deque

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
# 2. RÈGLES LOGIQUES (SI feu ALORS fumée) & FONCTIONS COMMUNES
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

def reconstruire_chemin(parents, but):
    """Remonte les parents depuis la sortie jusqu'au départ."""
    chemin = [but]
    while parents[chemin[-1]] is not None:
        chemin.append(parents[chemin[-1]])
    chemin.reverse()
    return chemin

def cout_chemin(grille, chemin):
    """Somme des coûts des cases traversées (hors case de départ)."""
    return sum(cout_case(grille[r][c]) for r, c in chemin[1:])


# ==========================================================
# 3. ALGORITHME 1 : BFS (Abdellah & Nada)
# ==========================================================
def bfs(grille, depart, sorties):
    """File FIFO : minimise le nombre de pas, ignore le coût de la fumée."""
    debut = time.perf_counter()
    r, c = depart
    if not (0 <= r < len(grille) and 0 <= c < len(grille[0])) or grille[r][c] in (1, 3):
        # Départ hors carte, dans un mur ou dans le feu : aucune évacuation possible.
        return [], float("inf"), 0, (time.perf_counter() - debut) * 1000
    buts = set(sorties)
    frontiere = deque([depart])
    parents = {depart: None}
    noeuds_explores = 0

    while frontiere:
        noeud = frontiere.popleft()
        noeuds_explores += 1
        if noeud in buts:
            chemin = reconstruire_chemin(parents, noeud)
            return chemin, cout_chemin(grille, chemin), noeuds_explores, (time.perf_counter() - debut) * 1000
        for voisin in voisins_valides(grille, noeud):
            if voisin not in parents:
                parents[voisin] = noeud
                frontiere.append(voisin)

    return [], float("inf"), noeuds_explores, (time.perf_counter() - debut) * 1000


# ==========================================================
# 4. ALGORITHME 2 : UCS (Aya & Houda)
# ==========================================================
def ucs(grille, depart, sorties):
    """File de priorité (heapq) sur le coût g(n) : garantit le chemin le plus sûr."""
    debut = time.perf_counter()
    buts = set(sorties)
    compteur = 0
    frontiere = [(0, compteur, depart)]  # (g(n), compteur, case)
    g_cout = {depart: 0}
    parents = {depart: None}
    visites = set()
    noeuds_explores = 0

    while frontiere:
        g, _, noeud = heapq.heappop(frontiere)
        if noeud in visites:
            continue
        visites.add(noeud)
        noeuds_explores += 1

        if noeud in buts:
            chemin = reconstruire_chemin(parents, noeud)
            return chemin, g, noeuds_explores, (time.perf_counter() - debut) * 1000

        for voisin in voisins_valides(grille, noeud):
            if voisin in visites:
                continue
            nouveau_g = g + cout_case(grille[voisin[0]][voisin[1]])
            if voisin not in g_cout or nouveau_g < g_cout[voisin]:
                g_cout[voisin] = nouveau_g
                parents[voisin] = noeud
                compteur += 1
                heapq.heappush(frontiere, (nouveau_g, compteur, voisin))

    return [], float("inf"), noeuds_explores, (time.perf_counter() - debut) * 1000


# ==========================================================
# 5. ALGORITHME 3 : A* (Hajar, Fatima & Sara)
# ==========================================================
def heuristique_manhattan(pos, sorties):
    """Distance de Manhattan vers la sortie la plus proche."""
    return min(abs(pos[0] - s[0]) + abs(pos[1] - s[1]) for s in sorties)

def astar(grille, depart, sorties):
    """File de priorité sur f(n) = g(n) + h(n) : optimal ET rapide."""
    debut = time.perf_counter()
    buts = set(sorties)
    compteur = 0
    frontiere = [(heuristique_manhattan(depart, sorties), compteur, depart)]
    g_cout = {depart: 0}
    parents = {depart: None}
    visites = set()
    noeuds_explores = 0

    while frontiere:
        _, _, noeud = heapq.heappop(frontiere)
        if noeud in visites:
            continue
        visites.add(noeud)
        noeuds_explores += 1

        if noeud in buts:
            chemin = reconstruire_chemin(parents, noeud)
            return chemin, g_cout[noeud], noeuds_explores, (time.perf_counter() - debut) * 1000

        for voisin in voisins_valides(grille, noeud):
            if voisin in visites:
                continue
            nouveau_g = g_cout[noeud] + cout_case(grille[voisin[0]][voisin[1]])
            if voisin not in g_cout or nouveau_g < g_cout[voisin]:
                g_cout[voisin] = nouveau_g
                parents[voisin] = noeud
                f_v = nouveau_g + heuristique_manhattan(voisin, sorties)
                compteur += 1
                heapq.heappush(frontiere, (f_v, compteur, voisin))

    return [], float("inf"), noeuds_explores, (time.perf_counter() - debut) * 1000


# ==========================================================
# 6. TEST COMPARATIF DES 3 ALGORITHMES
# ==========================================================
if __name__ == "__main__":
    grille = appliquer_regles_fumee(grille_scenario_1)
    algos = [("BFS", bfs), ("UCS", ucs), ("A*", astar)]

    print(f"{'Algo':<6} | {'Pas':<4} | {'Coût (Risque)':<14} | {'Nœuds explorés':<15} | {'Temps (ms)'}")
    print("-" * 65)
    for nom, algo in algos:
        chemin, cout, explores, temps = algo(grille, depart_1, sorties_1)
        pas = len(chemin) - 1 if chemin else "–"      # "–" = aucune sortie accessible
        print(f"{nom:<6} | {pas!s:<4} | {cout:<14} | {explores:<15} | {temps:.4f} ms")
