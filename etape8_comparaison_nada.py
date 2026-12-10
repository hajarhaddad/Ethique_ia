"""ÉTAPES 8 & 9 (Nada) : comparaison BFS / UCS / A* sur la carte officielle."""
import heapq, math, time, copy
from collections import deque
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# 0=libre 1=mur 2=sortie 3=feu 4=fumée
G = [
    [1,1,1,1,1,2,1,1,1,1],
    [1,0,0,1,4,4,4,0,0,1],
    [1,0,1,1,4,3,4,1,0,1],
    [1,0,0,0,4,4,4,1,0,1],
    [1,1,1,0,1,3,4,1,0,1],
    [1,0,0,0,4,4,4,0,0,2],
    [1,0,1,1,1,1,1,1,0,1],
    [1,0,0,0,1,0,0,0,0,1],
    [1,0,1,0,0,0,0,0,0,1],
    [1,1,1,1,1,1,1,1,1,1]]
DEPART, SORTIES = (8, 1), [(0, 5), (5, 9)]

def fumee(g):
    g = copy.deepcopy(g)
    for r in range(10):
        for c in range(10):
            if G[r][c] == 3:
                for dr in (-1,0,1):
                    for dc in (-1,0,1):
                        nr, nc = r+dr, c+dc
                        if 0<=nr<10 and 0<=nc<10 and g[nr][nc]==0: g[nr][nc]=4
    return g

def cout(v): return 5 if v == 4 else 1

def voisins(g, p):
    for dr, dc in [(-1,0),(1,0),(0,-1),(0,1)]:
        r, c = p[0]+dr, p[1]+dc
        if 0<=r<10 and 0<=c<10 and g[r][c] not in (1,3): yield (r,c)

def chemin_de(parent, n):
    ch = []
    while n is not None: ch.append(n); n = parent[n]
    return ch[::-1]

def cout_chemin(g, ch): return sum(cout(g[r][c]) for r, c in ch[1:])

def bfs(g):
    t = time.perf_counter(); q = deque([DEPART]); parent = {DEPART: None}; n = 0
    while q:
        cur = q.popleft(); n += 1
        if cur in SORTIES:
            ch = chemin_de(parent, cur)
            return ch, cout_chemin(g, ch), n, (time.perf_counter()-t)*1000
        for v in voisins(g, cur):
            if v not in parent: parent[v] = cur; q.append(v)

def informe(g, h):
    t = time.perf_counter(); cnt = 0
    pq = [(h(DEPART), 0, 0, DEPART)]; gs = {DEPART: 0}; parent = {DEPART: None}; vis = set(); n = 0
    while pq:
        _, _, gc, cur = heapq.heappop(pq)
        if cur in vis: continue
        vis.add(cur); n += 1
        if cur in SORTIES:
            return chemin_de(parent, cur), gc, n, (time.perf_counter()-t)*1000
        for v in voisins(g, cur):
            ng = gc + cout(g[v[0]][v[1]])
            if v not in vis and (v not in gs or ng < gs[v]):
                gs[v] = ng; parent[v] = cur; cnt += 1
                heapq.heappush(pq, (ng + h(v), cnt, ng, v))

ucs = lambda g: informe(g, lambda p: 0)
astar = lambda g: informe(g, lambda p: min(math.hypot(p[0]-s[0], p[1]-s[1]) for s in SORTIES))

def moyenne(f, g, k=300):
    t = time.perf_counter()
    for _ in range(k): f(g)
    return (time.perf_counter()-t)*1000/k

if __name__ == "__main__":
    g = fumee(G)
    noms = ["BFS", "UCS", "A*"]
    res = [bfs(g), ucs(g), astar(g)]
    pas = [len(r[0])-1 for r in res]
    couts = [r[1] for r in res]
    noeuds = [r[2] for r in res]
    temps = [moyenne(f, g) for f in (bfs, ucs, astar)]
    print(f"{'Algo':<5}|{'Pas':>4}|{'Coût':>5}|{'Nœuds':>6}|{'Temps ms':>9}| sortie")
    for i, n in enumerate(noms):
        print(f"{n:<5}|{pas[i]:>4}|{couts[i]:>5}|{noeuds[i]:>6}|{temps[i]:>9.4f}| {res[i][0][-1]}")
    fig, ax = plt.subplots(1, 4, figsize=(16, 4))
    for a, (titre, vals) in zip(ax, [("Coût du chemin", couts), ("Nombre de pas", pas),
                                      ("Nœuds explorés", noeuds), ("Temps (ms)", temps)]):
        b = a.bar(noms, vals, color=["#4C78A8", "#F58518", "#54A24B"])
        a.set_title(titre); a.bar_label(b, fmt="%.4g")
    plt.suptitle("Comparaison BFS / UCS / A* — évacuation 10x10")
    plt.tight_layout(); plt.savefig("comparaison_algorithmes.png", dpi=150)
