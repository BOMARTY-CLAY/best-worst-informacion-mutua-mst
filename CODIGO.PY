"""
Analisis Best vs Worst - Informacion Mutua, Kruskal y Prim
Genera: matrices de informacion mutua, arboles KRUSKAL y PRIM (Best y Worst)
y grafico comparativo de entropias.

Requiere: best.csv y worst.csv en el mismo directorio, con columnas:
x1, x2, x3, x4, x5, x6, x9
"""

import pandas as pd
import numpy as np
import math
import matplotlib.pyplot as plt
import seaborn as sns
import networkx as nx

order = ['x1', 'x2', 'x3', 'x4', 'x5', 'x6', 'x9']

df_best = pd.read_csv('best.csv')[order]
df_worst = pd.read_csv('worst.csv')[order]


# ---- 1. Entropia ----
def entropy(col):
    total = len(col)
    freqs = {}
    for v in col:
        freqs[v] = freqs.get(v, 0) + 1
    H = 0
    for f in freqs.values():
        p = f / total
        if p > 0:
            H -= p * math.log2(p)
    return H


# ---- 2. Informacion mutua ----
def mutual_information(x, y):
    total = len(x)
    hx = entropy(x)
    hy = entropy(y)
    freqs = {}
    for a, b in zip(x, y):
        freqs[(a, b)] = freqs.get((a, b), 0) + 1
    hxy = 0
    for f in freqs.values():
        p = f / total
        if p > 0:
            hxy -= p * math.log2(p)
    return hx + hy - hxy


# ---- 3. Matriz de IM (diagonal = entropia, resto = IM) ----
def mi_matrix(df, cols):
    n = len(cols)
    M = pd.DataFrame(np.zeros((n, n)), index=cols, columns=cols)
    for i, c1 in enumerate(cols):
        for j, c2 in enumerate(cols):
            if i == j:
                M.loc[c1, c2] = entropy(df[c1])
            elif i < j:
                v = mutual_information(df[c1], df[c2])
                M.loc[c1, c2] = v
                M.loc[c2, c1] = v
    return M


M_best = mi_matrix(df_best, order)
M_worst = mi_matrix(df_worst, order)

print("MATRIZ IM - BEST")
print(M_best.round(4))
print("\nMATRIZ IM - WORST")
print(M_worst.round(4))


# ---- 4. Matrices de informacion mutua (imagen tipo mapa de calor) ----
for M, nombre in [(M_best, "best"), (M_worst, "worst")]:
    plt.figure(figsize=(8, 7))
    sns.heatmap(M, annot=True, cmap="YlOrRd", fmt=".3f",
                cbar_kws={'label': 'IM [bits]'})
    plt.title(f"Matriz de Informacion Mutua 7x7 -- {nombre.capitalize()}")
    plt.tight_layout()
    plt.savefig(f"matriz_im_{nombre}.png", dpi=150)
    plt.close()


# ---- 5. Kruskal (maximo peso) ----
def encontrar(padres, nodo):
    if padres[nodo] == nodo:
        return nodo
    return encontrar(padres, padres[nodo])


def unir(padres, rango, x, y):
    if rango[x] < rango[y]:
        padres[x] = y
    elif rango[x] > rango[y]:
        padres[y] = x
    else:
        padres[y] = x
        rango[x] += 1


def kruskal_artesanal(nodos, matriz):
    aristas = []
    for i, n1 in enumerate(nodos):
        for j, n2 in enumerate(nodos):
            if i < j:
                peso = matriz.loc[n1, n2]
                aristas.append((peso, n1, n2))
    aristas.sort(reverse=True)
    padres = {n: n for n in nodos}
    rango = {n: 0 for n in nodos}
    mst = []
    for peso, u, v in aristas:
        ru, rv = encontrar(padres, u), encontrar(padres, v)
        if ru != rv:
            mst.append((u, v, peso))
            unir(padres, rango, ru, rv)
        if len(mst) == len(nodos) - 1:
            break
    return mst


# ---- 6. Prim (maximo peso) ----
def prim_artesanal(nodos, matriz):
    visitados = {nodos[0]}
    mst = []
    while len(visitados) < len(nodos):
        mejor_peso = -1
        mejor_arista = None
        for u in visitados:
            for v in nodos:
                if v not in visitados:
                    peso = matriz.loc[u, v]
                    if peso > mejor_peso:
                        mejor_peso = peso
                        mejor_arista = (u, v, peso)
        mst.append(mejor_arista)
        visitados.add(mejor_arista[1])
    return mst


# ---- 7. Dibujar arbol (Kruskal o Prim) ----
def dibujar_arbol(arbol, nodos, titulo, archivo, color_nodo, color_arista):
    G = nx.Graph()
    for n in nodos:
        G.add_node(n)
    for u, v, w in arbol:
        G.add_edge(u, v, weight=w)
    pos = nx.circular_layout(G)
    total = sum(w for _, _, w in arbol)
    plt.figure(figsize=(6.5, 6.5))
    nx.draw_networkx_nodes(G, pos, node_size=2200, node_color=color_nodo)
    nx.draw_networkx_labels(G, pos, font_weight='bold', font_color='white')
    widths = [3 + w * 5 for _, _, w in arbol]
    nx.draw_networkx_edges(G, pos, width=widths, edge_color=color_arista)
    labels = {(u, v): f"{d['weight']:.3f}" for u, v, d in G.edges(data=True)}
    nx.draw_networkx_edge_labels(G, pos, edge_labels=labels, font_size=8)
    plt.title(f"{titulo}\nPeso total = {total:.4f} bits")
    plt.axis('off')
    plt.tight_layout()
    plt.savefig(archivo, dpi=150)
    plt.close()


# ---- 8. Ejecutar KRUSKAL y PRIM por subconjunto ----
nodos = order
resultados = {}

for label, data, color_n, color_e in [
    ('Best', df_best, '#4C72B0', '#C44E52'),
    ('Worst', df_worst, '#8172B2', '#DD8452'),
]:
    M = mi_matrix(data, nodos)
    arbol_kruskal = kruskal_artesanal(nodos, M)
    arbol_prim = prim_artesanal(nodos, M)
    total_kruskal = sum(w for _, _, w in arbol_kruskal)
    total_prim = sum(w for _, _, w in arbol_prim)

    print(f"\n=== {label} ===")
    print("KRUSKAL:")
    for u, v, w in arbol_kruskal:
        print(f"  {u} - {v}: {w:.4f}")
    print(f"  Peso total = {total_kruskal:.4f}")

    print("PRIM:")
    for u, v, w in arbol_prim:
        print(f"  {u} - {v}: {w:.4f}")
    print(f"  Peso total = {total_prim:.4f}")

    print(f"Coinciden Kruskal y Prim: {abs(total_kruskal - total_prim) < 1e-6}")

    sufijo = label.lower()
    dibujar_arbol(arbol_kruskal, nodos, f"Arbol KRUSKAL -- {label} (maximo peso)",
                  f"kruskal_{sufijo}.png", color_n, color_e)
    dibujar_arbol(arbol_prim, nodos, f"Arbol PRIM -- {label} (maximo peso)",
                  f"prim_{sufijo}.png", color_n, color_e)

    resultados[label] = {'MI': M, 'kruskal': arbol_kruskal, 'prim': arbol_prim,
                          'peso': total_kruskal}


# ---- 9. Comparacion de entropias (grafico) ----
ent_best = [M_best.loc[c, c] for c in nodos]
ent_worst = [M_worst.loc[c, c] for c in nodos]

fig, axes = plt.subplots(1, 2, figsize=(12, 5))
axes[0].bar(nodos, ent_best, color='#4C72B0')
axes[0].set_title(f"Best (Y=1)\n({len(df_best)} filas)")
axes[0].set_ylabel("H(X) [bits]")
axes[1].bar(nodos, ent_worst, color='#8172B2')
axes[1].set_title(f"Worst (Y=0)\n({len(df_worst)} filas)")
fig.suptitle("Comparacion de Entropias: Best vs Worst")
plt.tight_layout()
plt.savefig("entropias_comparacion.png", dpi=150)
plt.close()


# ---- 10. KRUSKAL y PRIM lado a lado (Best vs Worst) ----
def dibujar_en_eje(ax, arbol, nodos, titulo, color_nodo, color_arista):
    G = nx.Graph()
    for n in nodos:
        G.add_node(n)
    for u, v, w in arbol:
        G.add_edge(u, v, weight=w)
    pos = nx.circular_layout(G)
    total = sum(w for _, _, w in arbol)
    nx.draw_networkx_nodes(G, pos, node_size=1800, node_color=color_nodo, ax=ax)
    nx.draw_networkx_labels(G, pos, font_weight='bold', font_color='white', ax=ax)
    widths = [2.5 + w * 4 for _, _, w in arbol]
    nx.draw_networkx_edges(G, pos, width=widths, edge_color=color_arista, ax=ax)
    labels = {(u, v): f"{d['weight']:.3f}" for u, v, d in G.edges(data=True)}
    nx.draw_networkx_edge_labels(G, pos, edge_labels=labels, font_size=7, ax=ax)
    ax.set_title(f"{titulo}\nPeso = {total:.4f} bits")
    ax.axis('off')


# Kruskal: Best vs Worst
fig, axes = plt.subplots(1, 2, figsize=(13, 6))
dibujar_en_eje(axes[0], resultados['Best']['kruskal'], nodos, "KRUSKAL -- Best (Y=1)",
               '#4C72B0', '#C44E52')
dibujar_en_eje(axes[1], resultados['Worst']['kruskal'], nodos, "KRUSKAL -- Worst (Y=0)",
               '#8172B2', '#DD8452')
fig.suptitle("Comparacion KRUSKAL: Best vs Worst")
plt.tight_layout()
plt.savefig("kruskal_comparacion.png", dpi=150)
plt.close()

# Prim: Best vs Worst
fig, axes = plt.subplots(1, 2, figsize=(13, 6))
dibujar_en_eje(axes[0], resultados['Best']['prim'], nodos, "PRIM -- Best (Y=1)",
               '#4C72B0', '#C44E52')
dibujar_en_eje(axes[1], resultados['Worst']['prim'], nodos, "PRIM -- Worst (Y=0)",
               '#8172B2', '#DD8452')
fig.suptitle("Comparacion PRIM: Best vs Worst")
plt.tight_layout()
plt.savefig("prim_comparacion.png", dpi=150)
plt.close()

print("\nARCHIVOS GENERADOS:")
print("matriz_im_best.png, matriz_im_worst.png")
print("kruskal_best.png, prim_best.png")
print("kruskal_worst.png, prim_worst.png")
print("entropias_comparacion.png")
print("kruskal_comparacion.png, prim_comparacion.png")