"""
test_bfs.py - Tests de la fonction bfs() de evacuation_ia.py
Lancer avec :  python test_bfs.py
"""

from evacuation_ia import (bfs, ucs, appliquer_regles_fumee,
                           grille_scenario_1, depart_1, sorties_1, voisins_valides)

reussis = 0


def verifier(nom, condition):
    global reussis
    if not condition:
        raise AssertionError(f"ÉCHEC : {nom}")
    reussis += 1
    print(f"OK   {nom}")


def chemin_valide(grille, chemin):
    """Chaque pas va vers une case voisine franchissable (ni mur ni feu)."""
    return all(b in voisins_valides(grille, a) for a, b in zip(chemin, chemin[1:]))


# ---------- 1. Carte officielle ----------
grille = appliquer_regles_fumee(grille_scenario_1)
chemin, cout, explores, temps = bfs(grille, depart_1, sorties_1)

verifier("renvoie 4 valeurs (chemin, cout, noeuds_explores, temps_ms)",
         len(bfs(grille, depart_1, sorties_1)) == 4)
verifier("le chemin commence au départ (8,1)", chemin[0] == depart_1)
verifier("le chemin finit sur une sortie", chemin[-1] in sorties_1)
verifier("chaque pas est légal (pas de mur, pas de feu, pas de saut)", chemin_valide(grille, chemin))
verifier("11 pas vers (5,9)", len(chemin) - 1 == 11 and chemin[-1] == (5, 9))
verifier("coût 23 (3 cases de fumée)", cout == 23)
verifier("40 noeuds explorés", explores == 40)
verifier("temps mesuré en ms (positif)", temps > 0)

# ---------- 2. BFS = moins de pas, UCS = moins de coût ----------
resultat_ucs = ucs(grille, depart_1, sorties_1)
if resultat_ucs is None:
    print("--   comparaison avec UCS ignorée (ucs pas encore implémentée)")
else:
    chemin_u, cout_u, _, _ = resultat_ucs
    verifier("BFS fait moins (ou autant) de pas qu'UCS", len(chemin) <= len(chemin_u))
    verifier("UCS coûte moins (ou autant) que BFS", cout_u <= cout)

# ---------- 3. Cas particuliers ----------
enfermé = [[1, 1, 1],
           [1, 0, 1],
           [1, 1, 2]]
c, k, e, t = bfs(enfermé, (1, 1), [(2, 2)])
verifier("aucune sortie accessible -> chemin [] et coût infini", c == [] and k == float("inf"))

c, k, e, t = bfs(grille, (5, 9), sorties_1)
verifier("départ déjà sur une sortie -> 0 pas, coût 0", c == [(5, 9)] and k == 0)

bloque = [[1, 1, 1, 1, 1],
          [1, 0, 3, 0, 2],
          [1, 1, 1, 1, 1]]
c, k, e, t = bfs(bloque, (1, 1), [(1, 4)])
verifier("le feu bloque le couloir -> pas de chemin", c == [])

deux = [[2, 0, 0, 0, 0, 0, 2]]
c, k, e, t = bfs(deux, (0, 2), [(0, 0), (0, 6)])
verifier("deux sorties -> va à la plus proche (0,0)", c[-1] == (0, 0) and len(c) - 1 == 2)

# ---------- 4. Toutes les sorties bloquées (sécurité de la démo) ----------
feu_sorties = [ligne[:] for ligne in grille_scenario_1]
feu_sorties[0][5] = 3
feu_sorties[5][9] = 3
c, k, e, t = bfs(appliquer_regles_fumee(feu_sorties), depart_1, sorties_1)
verifier("carte 10x10, feu SUR les 2 sorties -> [] et coût infini, pas de plantage",
         c == [] and k == float("inf") and e > 0)

feu_devant = [ligne[:] for ligne in grille_scenario_1]
feu_devant[1][5] = 3
feu_devant[5][8] = 3
c, k, e, t = bfs(appliquer_regles_fumee(feu_devant), depart_1, sorties_1)
verifier("carte 10x10, feu DEVANT les 2 sorties -> [] et coût infini", c == [] and k == float("inf"))

c, k, e, t = bfs(grille, depart_1, [])
verifier("liste de sorties vide -> [] et coût infini", c == [] and k == float("inf"))

feu_depart = [ligne[:] for ligne in grille]
feu_depart[8][1] = 3
c, k, e, t = bfs(feu_depart, depart_1, sorties_1)
verifier("feu sur la case de départ -> pas de chemin, 0 noeud exploré", c == [] and e == 0)

carte_originale = [ligne[:] for ligne in grille]
bfs(grille, depart_1, sorties_1)
verifier("bfs ne modifie pas la grille", grille == carte_originale)

print(f"\n{reussis} tests réussis sur {reussis}")
