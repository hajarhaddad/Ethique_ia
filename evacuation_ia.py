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





# ==========================================================
# 4. EMPLACEMENTS POUR LES 2 AUTRES GROUPES
# ==========================================================
def reconstruire_chemin(parents, but):
    """Remonte les parents depuis la sortie jusqu'au départ."""
    chemin = [but]
    while parents[chemin[-1]] is not None:
        chemin.append(parents[chemin[-1]])
    chemin.reverse()
    return chemin

def cout_chemin(grille, chemin):
    """Somme des coûts des cases dans lesquelles on entre (la case de départ n'est pas payée)."""
    return sum(cout_case(grille[r][c]) for r, c in chemin[1:])


def bfs(grille, depart, sorties):
    """BFS (Abdellah & Nada) : file FIFO, minimise le NOMBRE de pas, ignore le coût de la fumée.
    Retour : chemin, cout, noeuds_explores, temps_ms  (chemin = [] et cout = inf si aucune sortie)."""
    debut = time.perf_counter()
    buts = set(sorties)
    frontiere = deque([depart])
    parents = {depart: None}          # sert aussi d'ensemble des cases déjà vues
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


def ucs(grille, depart, sorties):
    """À implémenter par Aya & Houda (avec heapq sur le coût g(n))."""
    pass


# ==========================================================
# 5. TEST RAPIDE DES ALGORITHMES
# ==========================================================
if __name__ == "__main__":
    grille = appliquer_regles_fumee(grille_scenario_1)
    algos = [("BFS", bfs), ("UCS", ucs)]
    if "astar" in globals():                      # A* du groupe de Hajar, s'il est présent
        algos.append(("A*", astar))

    for nom, algo in algos:
        resultat = algo(grille, depart_1, sorties_1)
        if resultat is None:                      # fonction encore vide (pass)
            print(f"=== {nom} : pas encore implémenté ===\n")
            continue
        chemin, cout, explores, temps = resultat
        print(f"=== RÉSULTAT {nom} ===")
        print(f"Chemin trouvé ({len(chemin)-1} pas) : {chemin}")
        print(f"Coût total (sécurité) : {cout}")
        print(f"Nœuds explorés : {explores}")
        print(f"Temps d'exécution : {temps:.4f} ms\n")
