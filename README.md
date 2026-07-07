# Best vs Worst — Información Mutua y Árboles de Expansión Máxima (Kruskal / Prim)

Análisis comparativo de dos subconjuntos de datos (**Best**, Y=1, y **Worst**, Y=0) mediante entropía de Shannon, información mutua y árboles de expansión máxima, implementado completamente desde cero en Python (sin librerías de MST preconstruidas).

## 📋 Descripción del proyecto

Este proyecto calcula, para cada subconjunto del dataset:

- La **entropía de Shannon** de 7 variables discretas (X1, X2, X3, X4, X5, X6, X9).
- La **matriz de información mutua** 7×7 entre todas las variables.
- El **árbol de expansión máxima (MST)** sobre el grafo completo de 7 nodos, calculado con dos algoritmos implementados manualmente:
  - **Kruskal** (ordenamiento de aristas + estructura *union-find*)
  - **Prim** (crecimiento del árbol desde un nodo semilla)

El objetivo es identificar qué relaciones estadísticas entre variables se mantienen estables entre las clases *Best* y *Worst*, y cuáles cambian — siendo estas últimas candidatas a variables discriminativas para un futuro clasificador.

## 🗂️ Estructura del repositorio

```
├── CODIGO.PY                    # Script principal: entropía, IM, Kruskal y Prim
├── best.csv                     # Subconjunto Best (Y=1), 502 filas
├── worst.csv                    # Subconjunto Worst (Y=0), 498 filas
├── informe.tex                  # Informe completo en LaTeX
├── imagenes/                    # Gráficos generados automáticamente
│   ├── heatmap_best.png
│   ├── heatmap_worst.png
│   ├── mst_best.png
│   ├── mst_worst.png
│   └── entropias_comparacion.png
└── README.md
```

## ⚙️ Requisitos

```bash
pip install pandas numpy matplotlib seaborn networkx
```

## ▶️ Ejecución

```bash
python CODIGO.PY
```

El script lee `best.csv` y `worst.csv`, calcula las matrices de información mutua, construye los árboles máximos con Kruskal y Prim, y genera automáticamente todas las imágenes usadas en el informe.

## 📊 Resultados principales

| Aspecto | Best (Y=1) | Worst (Y=0) |
|---|---|---|
| Filas del subconjunto | 502 | 498 |
| Peso total del MST | **2.8337 bits** | **2.8092 bits** |
| Arista más fuerte | X6–X9: 0.9974 | X6–X9: 0.9998 |
| Conexión de X3 | vía X1 | vía X9 |
| Kruskal = Prim | ✔️ | ✔️ |

La variable **X3** es la más discriminativa entre clases: cambia su punto de conexión en el árbol según la clase, mientras que el núcleo de dependencias X1–X5–X2 y X6–X9 se mantiene estable en ambas.

## 👤 Autor

**Boris Omar Calsina Chipana**
Escuela Profesional de Ingeniería de Sistemas
Universidad Nacional del Altiplano — Puno, Perú
Curso: Lenguajes de Programación — Semestre VII
Docente: Ing. Juárez Ruelas José Luis

## 📚 Referencias

- Shannon, C. E. (1948). *A Mathematical Theory of Communication*. Bell System Technical Journal.
- Chow, C., & Liu, C. (1968). *Approximating discrete probability distributions with dependence trees*. IEEE Transactions on Information Theory.
- Kruskal, J. B. (1956). *On the shortest spanning subtree*. Proc. American Mathematical Society.
- Prim, R. C. (1957). *Shortest connection networks*. Bell System Technical Journal.
