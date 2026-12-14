import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler
from const import FIG_DIR, VARIABLES_ACP

# On calcule l'acp sur les variables quantitatives
# On enlève les jeux avec une case vide puis on centre-réduit les variables
# Retourne et affiche le % d'inertie de chaque axe et la correlation de chaque variable avec les 3 premiers axes
def acp(df):
    donnees = df[VARIABLES_ACP].dropna()
    z = StandardScaler().fit_transform(donnees)
    modele = PCA()
    coords = modele.fit_transform(z)
    #on crer les axes seon le nbr de var 
    noms_axes = []
    for i in range(len(VARIABLES_ACP)):
        noms_axes.append("axe" + str(i + 1))
    inertie = pd.DataFrame({
        "inertie_%": modele.explained_variance_ratio_ * 100,
        "cumul_%": modele.explained_variance_ratio_.cumsum() * 100,
    }, index=noms_axes)
    print(len(donnees), "jeux dans l'acp")
    print(inertie.round(1).to_string())
    #on calcule la correlations entre chaque varriable et chaque axe
    correlations = pd.DataFrame(index=VARIABLES_ACP, columns=noms_axes, dtype=float)
    for i in range(len(noms_axes)):
        for j in range(len(VARIABLES_ACP)):
            correlations.iloc[j, i] = np.corrcoef(z[:, j], coords[:, i])[0, 1]
    print(correlations.iloc[:, :3].round(2).to_string())
    return modele, coords, correlations

# Dessine les 2 graphiques de l'acp et les enregistres dans le dossier figures
# Retroune un ebouli le % d'inertie de chaque axe en barres et le cumul en rouge pour voir combien d'axes garder
# Et un cercle des correlations une fleche par variable sur les axes 1 et 2

def graphiques_acp(modele, correlations):
    FIG_DIR.mkdir(exist_ok=True)
    inertie = modele.explained_variance_ratio_ * 100
    axes = range(1, len(inertie) + 1)

    plt.figure(figsize=(7, 4))
    plt.bar(axes, inertie, color="steelblue")
    plt.plot(axes, inertie.cumsum(), marker="o", color="red")
    plt.axhline(80, linestyle="--", color="grey")
    plt.xlabel("axe")
    plt.ylabel("% d'inertie")
    plt.title("Eboulis des valeurs propres")
    plt.tight_layout()
    plt.savefig(FIG_DIR / "acp_eboulis.png")
    plt.close()

    fig, ax = plt.subplots(figsize=(7, 7))
    ax.add_patch(plt.Circle((0, 0), 1, fill=False, color="grey"))
    for nom in correlations.index:
        x = correlations.loc[nom, "axe1"]
        y = correlations.loc[nom, "axe2"]
        ax.arrow(0, 0, x, y, head_width=0.03, length_includes_head=True, color="steelblue")
        ax.text(x * 1.12, y * 1.12, nom, ha="center", fontsize=8)
    ax.axhline(0, color="grey", linewidth=0.5)
    ax.axvline(0, color="grey", linewidth=0.5)
    ax.set_xlim(-1.2, 1.2)
    ax.set_ylim(-1.2, 1.2)
    ax.set_aspect("equal")
    ax.set_xlabel("axe 1 (" + str(round(inertie[0], 1)) + " %)")
    ax.set_ylabel("axe 2 (" + str(round(inertie[1], 1)) + " %)")
    ax.set_title("Cercle des correlations")
    plt.tight_layout()
    plt.savefig(FIG_DIR / "acp_cercle.png")
    plt.close()