"""
ÉTAPE 7 — Optimisation & Heuristiques A*  (Fatima)
====================================================
- astar() accepte maintenant le choix de l'heuristique : "manhattan" ou "euclidienne"
- Comparaison des 2 heuristiques sur la carte normale
- Test d'adaptation : un feu bloque le couloir de droite -> A* recalcule un autre chemin

À fusionner dans evacuation_complet.py : remplacer l'ancienne astar() et
heuristique_manhattan() par la section 3 ci-dessous (le reste est identique).
"""
import heapq
import math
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


# ==========================================================
# 3. ALGORITHME A* AVEC CHOIX DE L'HEURISTIQUE (Étape 7 - Fatima)
# ==========================================================
def heuristique_manhattan(pos, sorties):
    """|dx| + |dy| vers la sortie la plus proche.
    Admissible : on se déplace en 4 directions et chaque pas coûte au moins 1."""
    return min(abs(pos[0] - s[0]) + abs(pos[1] - s[1]) for s in sorties)

def heuristique_euclidienne(pos, sorties):
    """Distance à vol d'oiseau sqrt(dx² + dy²) vers la sortie la plus proche.
    Admissible aussi (toujours <= Manhattan), mais moins précise sur une grille 4-directions."""
    return min(math.hypot(pos[0] - s[0], pos[1] - s[1]) for s in sorties)

HEURISTIQUES = {
    "manhattan": heuristique_manhattan,
    "euclidienne": heuristique_euclidienne,
}

def astar(grille, depart, sorties, heuristique="manhattan"):
    """A* : f(n) = g(n) + h(n).
    heuristique : "manhattan" (par défaut) ou "euclidienne".
    Retour : chemin, cout, noeuds_explores, temps_ms  (chemin = [] et cout = inf si aucune sortie)."""
    h = HEURISTIQUES[heuristique]
    debut = time.perf_counter()
    buts = set(sorties)

    # File de priorité : (f(n), compteur, position) — le compteur départage les égalités
    open_list = []
    compteur = 0
    heapq.heappush(open_list, (h(depart, sorties), compteur, depart))

    g_score = {depart: 0}
    parent = {depart: None}
    visites = set()
    noeuds_explores = 0

    while open_list:
        _, _, courant = heapq.heappop(open_list)

        if courant in visites:
            continue
        visites.add(courant)
        noeuds_explores += 1

        # Condition d'arrêt : sortie atteinte
        if courant in buts:
            chemin = []
            noeud = courant
            while noeud is not None:
                chemin.append(noeud)
                noeud = parent[noeud]
            chemin.reverse()
            return chemin, g_score[courant], noeuds_explores, (time.perf_counter() - debut) * 1000

        # Explorer les voisins
        for v in voisins_valides(grille, courant):
            if v in visites:
                continue
            nouveau_g = g_score[courant] + cout_case(grille[v[0]][v[1]])
            if v not in g_score or nouveau_g < g_score[v]:
                g_score[v] = nouveau_g
                parent[v] = courant
                compteur += 1
                heapq.heappush(open_list, (nouveau_g + h(v, sorties), compteur, v))

    # Aucune sortie atteignable (toutes bloquées)
    return [], float("inf"), noeuds_explores, (time.perf_counter() - debut) * 1000


# ==========================================================
# 4. OUTILS D'AFFICHAGE POUR LES TESTS
# ==========================================================
SYMBOLES = {0: ".", 1: "#", 2: "S", 3: "F", 4: "~"}

def afficher_carte(grille, chemin=None, depart=None):
    chemin = set(chemin or [])
    for r, ligne in enumerate(grille):
        cases = []
        for c, val in enumerate(ligne):
            if (r, c) == depart:
                cases.append("D")
            elif (r, c) in chemin and val != 2:
                cases.append("*")
            else:
                cases.append(SYMBOLES[val])
        print("   " + " ".join(cases))
    print("   (D=départ  S=sortie  *=chemin  #=mur  F=feu  ~=fumée)")

def comparer_heuristiques(grille, depart, sorties, titre, repetitions=200):
    print(f"\n{'=' * 64}\n{titre}\n{'=' * 64}")
    resultats = {}
    for nom in HEURISTIQUES:
        chemin, cout, explores, _ = astar(grille, depart, sorties, nom)
        # Temps moyen sur plusieurs exécutions (un seul run est trop bruité à l'échelle de la ms)
        t0 = time.perf_counter()
        for _ in range(repetitions):
            astar(grille, depart, sorties, nom)
        temps = (time.perf_counter() - t0) * 1000 / repetitions
        resultats[nom] = (chemin, cout, explores, temps)

    print(f"{'Heuristique':<13}| {'Pas':>4} | {'Coût':>5} | {'Nœuds explorés':>14} | {'Temps (ms)':>10}")
    print("-" * 60)
    for nom, (chemin, cout, explores, temps) in resultats.items():
        pas = len(chemin) - 1 if chemin else "-"
        print(f"{nom:<13}| {pas:>4} | {cout:>5} | {explores:>14} | {temps:>10.4f}")

    chemin_m = resultats["manhattan"][0]
    print(f"\nChemin A* (Manhattan) vers {chemin_m[-1] if chemin_m else 'aucune sortie'} :")
    afficher_carte(grille, chemin_m, depart)
    return resultats


# ==========================================================
# 5. TESTS ÉTAPE 7
# ==========================================================
if __name__ == "__main__":
    # --- Test 1 : carte normale --------------------------------------------
    grille = appliquer_regles_fumee(grille_scenario_1)
    comparer_heuristiques(grille, depart_1, sorties_1,
                          "TEST 1 — Carte normale : Manhattan vs Euclidienne")

    # --- Test 2 : un feu bloque le couloir de droite -----------------------
    # Le chemin normal passe par (6, 8) pour rejoindre la sortie (5, 9).
    # On met le feu sur (6, 8) : le couloir est coupé, A* doit s'adapter.
    grille_feu = copy.deepcopy(grille_scenario_1)
    grille_feu[6][8] = 3
    grille_feu = appliquer_regles_fumee(grille_feu)
    comparer_heuristiques(grille_feu, depart_1, sorties_1,
                          "TEST 2 — Feu en (6,8) : le couloir vers la sortie Est est bloqué")

    # --- Test 3 : toutes les sorties bloquées ------------------------------
    grille_bloquee = copy.deepcopy(grille_scenario_1)
    grille_bloquee[6][8] = 3      # couloir Est coupé
    grille_bloquee[6][1] = 3      # couloir Ouest coupé -> plus aucun accès aux sorties
    grille_bloquee = appliquer_regles_fumee(grille_bloquee)
    chemin, cout, explores, _ = astar(grille_bloquee, depart_1, sorties_1)
    print(f"\n{'=' * 64}\nTEST 3 — Toutes les sorties inaccessibles\n{'=' * 64}")
    print(f"Chemin : {chemin if chemin else 'AUCUN'} | Coût : {cout} | Nœuds explorés : {explores}")
    print("-> A* termine proprement sans planter : l'interface peut afficher « aucune issue ».")
