import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import FuncFormatter, FixedLocator, NullLocator

from const import FIG_DIR, GENRES_CROISEMENT, GENRES_DISCRIMINANTE
from clean_data import charger, matrice_correlation
from acp import acp
from k_means import choisir_k, kmeans
from evaluation import discriminante_genre, discriminante_profil

DOSSIER = FIG_DIR / "rapport"

BLEU = "#2A75B3"
BLEU_CLAIR = "#66C0F4"
ORANGE = "#F0A04B"
ORANGE_FONCE = "#C9761E"
GRIS = "#9A9A9A"
GRIS_CLAIR = "#D9D9D9"
NOIR = "#333333"
LARGEUR = 6.2

STYLE = {
    "font.family": "DejaVu Sans",
    "font.size": 8.5,
    "axes.titlesize": 9,
    "axes.labelsize": 8.5,
    "axes.edgecolor": "#666666",
    "axes.linewidth": 0.6,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.titlelocation": "left",
    "xtick.color": "#555555",
    "ytick.color": "#555555",
    "xtick.major.width": 0.6,
    "ytick.major.width": 0.6,
    "legend.frameon": False,
    "legend.fontsize": 8,
    "savefig.dpi": 300,
    "savefig.bbox": "tight",
    "savefig.pad_inches": 0.03,
}

NOMS = {
    "log_hltb_main_hours": "durée HLTB (histoire)",
    "log_hltb_complete_hours": "durée HLTB (100 %)",
    "log_average_playtime_hours": "temps de jeu moyen",
    "log_ratio_achevement": "ratio d'achèvement",
    "log_steam_reviews_count": "nombre d'avis",
    "log_steamspy_owners": "propriétaires",
    "log_steam_recent_count": "avis 30 jours",
    "log_prix_usd": "prix",
    "steam_reviews_percent": "% avis positifs",
    "steam_recent_percent": "% positifs 30 jours",
    "wilson": "note de Wilson",
    "metacritic_score": "Metacritic presse",
    "metacritic_user_score": "Metacritic joueurs",
    "achievements": "succès",
    "discount_percent": "remise",
    "log_prix_par_heure": "prix par heure",
    "log_prix_par_heure_joue": "prix par heure jouée",
}
GENRES_FR = {"Racing": "Course", "RPG": "RPG", "Strategy": "Stratégie",
             "Simulation": "Simulation", "Casual": "Casual", "Action": "Action",
             "Adventure": "Aventure", "Indie": "Indépendant", "Free To Play": "Free to Play"}
PROFILS_FR = {"abandonne": "abandonné", "fini": "fini", "rejoue": "rejoué"}


def fr(x, decimales=1):
    return f"{x:,.{decimales}f}".replace(",", " ").replace(".", ",")


def virgule(ax, axe="both"):
    f = FuncFormatter(lambda v, p: f"{v:g}".replace(".", ","))
    if axe in ("both", "x"):
        ax.xaxis.set_major_formatter(f)
    if axe in ("both", "y"):
        ax.yaxis.set_major_formatter(f)


def graduations_log(ax, valeurs, axe="x"):
    axis = ax.xaxis if axe == "x" else ax.yaxis
    axis.set_major_locator(FixedLocator(valeurs))
    axis.set_minor_locator(NullLocator())
    axis.set_major_formatter(FuncFormatter(lambda v, p: f"{v:g}".replace(".", ",")))


def enregistrer(fig, nom):
    DOSSIER.mkdir(parents=True, exist_ok=True)
    fig.savefig(DOSSIER / (nom + ".png"))
    plt.close(fig)


# matrice de corrélation
def dessiner_correlation(corr):
    noms = [NOMS[v] for v in corr.columns]
    masque = np.triu(np.ones_like(corr, dtype=bool))
    bas = corr.mask(masque).iloc[1:, :-1]
    fig, ax = plt.subplots(figsize=(LARGEUR, 5.2))
    im = ax.imshow(bas, cmap="RdBu_r", vmin=-1, vmax=1)
    for i in range(bas.shape[0]):
        for j in range(i + 1):
            v = bas.iloc[i, j]
            if abs(v) >= 0.05:
                ax.text(j, i, fr(v, 2), ha="center", va="center", fontsize=5.5,
                        color="white" if abs(v) > 0.6 else NOIR)
    ax.set_xticks(range(len(noms) - 1), noms[:-1], rotation=55, ha="right", fontsize=7.5)
    ax.set_yticks(range(len(noms) - 1), noms[1:], fontsize=7.5)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.tick_params(length=0)
    barre = fig.colorbar(im, ax=ax, shrink=0.6, pad=0.02)
    barre.outline.set_visible(False)
    barre.ax.yaxis.set_major_formatter(FuncFormatter(lambda v, p: f"{v:g}".replace(".", ",")))
    enregistrer(fig, "correlation")


# éboulis et cercle des corrélations de l'acp
def dessiner_acp(modele, correlations):
    inertie = modele.explained_variance_ratio_ * 100
    cumul = inertie.cumsum()
    axes = np.arange(1, len(inertie) + 1)

    fig, ax = plt.subplots(figsize=(LARGEUR, 2.4))
    couleurs = [BLEU if c <= cumul[cumul >= 80][0] else GRIS_CLAIR for c in cumul]
    ax.bar(axes, inertie, color=couleurs, width=0.6)
    ax.plot(axes, cumul, color=NOIR, marker="o", ms=3, lw=0.9)
    for a, c in zip(axes, cumul):
        ax.text(a, c + 3, fr(c, 0) + " %", ha="center", fontsize=7.5)
    ax.axhspan(80, 90, color=BLEU_CLAIR, alpha=0.15, lw=0)
    ax.text(len(axes) + 0.45, 85, "80 à 90 %", va="center", ha="right", fontsize=7.5, color=BLEU)
    ax.set_xticks(axes, ["axe " + str(a) for a in axes])
    ax.set_ylabel("% d'inertie")
    ax.set_ylim(0, 108)
    ax.tick_params(axis="x", length=0)
    enregistrer(fig, "acp_eboulis")

    fig, axs = plt.subplots(1, 3, figsize=(LARGEUR, 2.75), gridspec_kw={"width_ratios": [1, 1, 0.85]})
    for ax, (a, b) in zip(axs[:2], [("axe1", "axe2"), ("axe1", "axe3")]):
        t = np.linspace(0, 2 * np.pi, 200)
        ax.plot(np.cos(t), np.sin(t), color=GRIS, lw=0.6)
        ax.axhline(0, color=GRIS_CLAIR, lw=0.5)
        ax.axvline(0, color=GRIS_CLAIR, lw=0.5)
        places = []
        for k, nom in enumerate(correlations.index, start=1):
            x = correlations.loc[nom, a]
            y = correlations.loc[nom, b]
            ax.annotate("", xy=(x, y), xytext=(0, 0),
                        arrowprops=dict(arrowstyle="-|>", color=BLEU, lw=0.9, mutation_scale=7))
            n = np.hypot(x, y)
            tx, ty = x + 0.11 * x / n, y + 0.11 * y / n
            for (px, py) in places:
                if abs(tx - px) < 0.11 and abs(ty - py) < 0.11:
                    ty = py + (0.12 if ty >= py else -0.12)
            places.append((tx, ty))
            ax.text(tx, ty, str(k), fontsize=7.5, ha="center", va="center", color=NOIR)
        ax.set_xlim(-1.1, 1.1)
        ax.set_ylim(-1.1, 1.1)
        ax.set_aspect("equal")
        i, j = int(a[-1]) - 1, int(b[-1]) - 1
        ax.set_xlabel("axe " + str(i + 1) + " (" + fr(inertie[i], 1) + " %)")
        ax.set_ylabel("axe " + str(j + 1) + " (" + fr(inertie[j], 1) + " %)")
        ax.set_xticks([-1, 0, 1])
        ax.set_yticks([-1, 0, 1])
        virgule(ax)
    axs[2].axis("off")
    for k, nom in enumerate(correlations.index, start=1):
        axs[2].text(0.0, 0.9 - (k - 1) * 0.13, str(k) + "  " + NOMS[nom], fontsize=7.5,
                    transform=axs[2].transAxes, va="center")
    fig.tight_layout(w_pad=1.2)
    enregistrer(fig, "acp_cercle")


# choix du nombre de groupes du k-means
def dessiner_choix_k(liste_k, inerties, silhouettes):
    i4 = liste_k.index(4)
    fig, (gauche, droite) = plt.subplots(1, 2, figsize=(LARGEUR, 2.3))
    gauche.plot(liste_k, inerties, color=BLEU, marker="o", ms=3.5, lw=1)
    gauche.plot(4, inerties[i4], marker="o", ms=7, mfc="none", mec=ORANGE_FONCE, mew=1.2)
    gauche.set_ylabel("inertie intra-classes")
    gauche.yaxis.set_major_formatter(FuncFormatter(lambda v, p: fr(v, 0)))
    droite.plot(liste_k, silhouettes, color=BLEU, marker="o", ms=3.5, lw=1)
    droite.plot(4, silhouettes[i4], marker="o", ms=7, mfc="none", mec=ORANGE_FONCE, mew=1.2)
    droite.set_ylabel("silhouette moyenne")
    droite.set_ylim(min(silhouettes) - 0.03, max(silhouettes) + 0.02)
    virgule(droite, "y")
    droite.text(4.2, silhouettes[i4] + 0.004, "k = 4 retenu", fontsize=7.5, color=ORANGE_FONCE)
    for ax in (gauche, droite):
        ax.set_xlabel("nombre de groupes k")
        ax.set_xticks(liste_k)
    fig.tight_layout(w_pad=2)
    enregistrer(fig, "kmeans_choix_k")


def nommer_clusters(df):
    med = df.groupby("cluster")[["hltb_main_hours", "ratio_achevement", "wilson"]].median()
    noms = {}
    reste = list(med.index)
    c = med.loc[reste, "ratio_achevement"].idxmin()
    noms[c] = "long et abandonné"
    reste.remove(c)
    c = med.loc[reste, "wilson"].idxmin()
    noms[c] = "mal noté"
    reste.remove(c)
    c = med.loc[reste, "hltb_main_hours"].idxmin()
    noms[c] = "petit et rejoué"
    reste.remove(c)
    noms[reste[0]] = "fini et bien noté"
    return noms


# nuage et genres des groupes du k-means
def dessiner_kmeans(df):
    noms = nommer_clusters(df)
    groupe = df["cluster"].map(noms)
    ordre = ["fini et bien noté", "petit et rejoué", "mal noté", "long et abandonné"]
    couleurs = {"fini et bien noté": BLEU, "petit et rejoué": BLEU_CLAIR,
                "mal noté": GRIS, "long et abandonné": ORANGE}
    effectifs = groupe.value_counts()

    jeux = df.loc[groupe.notna(), ["hltb_main_hours", "ratio_achevement"]].copy()
    jeux["groupe"] = groupe
    jeux = jeux.sample(7000, random_state=1)
    fig, ax = plt.subplots(figsize=(LARGEUR, 3.0))
    for g in ordre:
        e = jeux[jeux["groupe"] == g]
        ax.scatter(e["hltb_main_hours"], e["ratio_achevement"], s=2.5, lw=0, color=couleurs[g],
                   alpha=0.75, rasterized=True, label=g + " (" + fr(effectifs[g], 0) + " jeux)")
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.axhline(0.5, color=NOIR, lw=0.6, ls="--")
    ax.axhline(1, color=NOIR, lw=0.6, ls=":")
    boite = dict(boxstyle="square,pad=0.1", fc="white", ec="none", alpha=0.85)
    ax.text(0.105, 0.43, "0,5 : seuil d'abandon", fontsize=7.5, va="top", bbox=boite)
    ax.text(0.105, 1.15, "1 : temps joué = durée HLTB", fontsize=7.5, bbox=boite)
    graduations_log(ax, [0.1, 1, 10, 100, 1000], "x")
    graduations_log(ax, [0.01, 0.1, 0.5, 1, 10, 100], "y")
    ax.set_xlim(0.1, 1000)
    ax.set_ylim(0.005, 200)
    ax.set_xlabel("durée HLTB de l'histoire principale (h, échelle log)")
    ax.set_ylabel("ratio d'achèvement (log)")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.2), markerscale=4, handletextpad=0.2,
              fontsize=7.5, ncol=2, columnspacing=1.5)
    enregistrer(fig, "kmeans_nuage")

    parts = (df.groupby(groupe)[GENRES_CROISEMENT].mean() * 100).loc[ordre].T.round(0)
    fig, ax = plt.subplots(figsize=(LARGEUR, 2.7))
    ax.imshow(parts.values, cmap="Blues", vmin=0, vmax=90, aspect="auto")
    for i in range(parts.shape[0]):
        for j in range(parts.shape[1]):
            v = parts.values[i, j]
            ax.text(j, i, fr(v, 0) + " %", ha="center", va="center", fontsize=7.5,
                    color="white" if v > 55 else NOIR)
    ax.set_xticks(range(len(ordre)), ordre, fontsize=7.5)
    ax.xaxis.tick_top()
    ax.set_yticks(range(len(parts)), [GENRES_FR[g.replace("genre_", "")] for g in parts.index], fontsize=7.5)
    ax.tick_params(length=0)
    for s in ax.spines.values():
        s.set_visible(False)
    enregistrer(fig, "kmeans_genres")


# matrices de confusion de l'analyse discriminante
def dessiner_confusion(matrice_genre, matrice_profil):
    ordre_genre = [g for g in GENRES_DISCRIMINANTE if g in matrice_genre.index]
    ordre_profil = ["abandonne", "fini", "rejoue"]
    fig, axs = plt.subplots(1, 2, figsize=(LARGEUR, 3.1), gridspec_kw={"width_ratios": [1.55, 1]})
    for ax, matrice, ordre, noms, titre in [
            (axs[0], matrice_genre, ordre_genre, [GENRES_FR[g] for g in ordre_genre],
             "genre principal (5 variables)"),
            (axs[1], matrice_profil, ordre_profil, [PROFILS_FR[p] for p in ordre_profil],
             "profil d'achèvement (avant achat)")]:
        m = matrice.loc[ordre, ordre].values
        pct = m / m.sum(axis=1, keepdims=True) * 100
        ax.imshow(pct, cmap="Blues", vmin=0, vmax=100)
        for i in range(pct.shape[0]):
            for j in range(pct.shape[1]):
                ax.text(j, i, fr(pct[i, j], 0), ha="center", va="center", fontsize=6.8,
                        color="white" if pct[i, j] > 55 else NOIR)
        ax.set_xticks(range(len(noms)), noms, rotation=45, ha="right", fontsize=7.5)
        ax.set_yticks(range(len(noms)), noms, fontsize=7.5)
        ax.set_xlabel("classe prédite")
        ax.set_title(titre, fontsize=8.5)
        ax.tick_params(length=0)
        for sp in ax.spines.values():
            sp.set_visible(False)
    axs[0].set_ylabel("vraie classe")
    fig.tight_layout(w_pad=1.5)
    enregistrer(fig, "afd_confusion")


# distribution du ratio d'achevement
def dessiner_ratio(df):
    r = df["ratio_achevement"]
    bornes = np.logspace(-2, 2, 70)
    h, b = np.histogram(r, bins=bornes)
    debuts = b[:-1]
    fig, ax = plt.subplots(figsize=(LARGEUR, 2.6))
    ax.bar(debuts, h, width=np.diff(b), align="edge",
           color=[ORANGE if x < 0.5 else BLEU for x in debuts], lw=0)
    ax.set_xscale("log")
    graduations_log(ax, [0.01, 0.1, 0.5, 1, 1.5, 10, 100], "x")
    for seuil, style in [(0.5, "--"), (1, ":"), (1.5, "--")]:
        ax.axvline(seuil, color=NOIR, lw=0.6, ls=style)
    pct_abandon = (df["profil"] == "abandonne").mean() * 100
    pct_fini = (df["profil"] == "fini").mean() * 100
    pct_rejoue = (df["profil"] == "rejoue").mean() * 100
    ax.text(0.013, h.max() * 0.92, "abandonnés\n" + fr(pct_abandon, 1) + " % des jeux",
            color=ORANGE_FONCE, fontsize=8)
    ax.text(0.87, h.max() * 1.07, "finis " + fr(pct_fini, 1) + " %", fontsize=8, ha="center",
            color=NOIR, bbox=dict(boxstyle="square,pad=0.15", fc="white", ec="none"))
    ax.text(12, h.max() * 0.92, "rejoués\n" + fr(pct_rejoue, 1) + " %", fontsize=8, color=BLEU)
    ax.set_xlabel("ratio d'achèvement = temps de jeu moyen / durée HLTB (échelle log)")
    ax.set_ylabel("nombre de jeux")
    ax.set_ylim(0, h.max() * 1.18)
    ax.set_xlim(0.01, 100)
    enregistrer(fig, "ratio_distribution")


# abandon par genre
def dessiner_abandon_genre(df):
    jeux = df.dropna(subset=["genre_principal"])
    pct = jeux.groupby("genre_principal")["profil"].apply(lambda p: (p == "abandonne").mean() * 100)
    nombre = jeux["genre_principal"].value_counts()
    pct = pct.sort_values()
    y = np.arange(len(pct))
    fig, ax = plt.subplots(figsize=(LARGEUR, 2.5))
    ax.barh(y, pct.values, color=ORANGE, height=0.62)
    ensemble = (df["profil"] == "abandonne").mean() * 100
    ax.axvline(ensemble, color=NOIR, lw=0.6, ls="--")
    ax.text(ensemble + 0.4, -0.75, "ensemble : " + fr(ensemble, 1) + " %", fontsize=7.5, va="center")
    ax.set_ylim(-1.1, len(y) - 0.5)
    for yi, genre in enumerate(pct.index):
        ax.text(pct[genre] + 0.8, yi, fr(pct[genre], 1) + " %  (n = " + fr(nombre[genre], 0) + ")",
                va="center", fontsize=7.5, bbox=dict(boxstyle="square,pad=0.1", fc="white", ec="none"))
    ax.set_yticks(y, [GENRES_FR[g] for g in pct.index])
    ax.tick_params(axis="y", length=0)
    ax.set_xlabel("% de jeux abandonnés (ratio < 0,5)")
    ax.set_xlim(0, 58)
    enregistrer(fig, "abandon_genre")


# note de wilson par profil
def dessiner_note_profil(df):
    ordre = ["abandonne", "fini", "rejoue"]
    notes = [df.loc[df["profil"] == p, "wilson"].values for p in ordre]
    fig, ax = plt.subplots(figsize=(LARGEUR, 2.3))
    boites = ax.boxplot(notes, orientation="horizontal", widths=0.55, showfliers=False, patch_artist=True,
                        medianprops=dict(color=NOIR, lw=1.2), whiskerprops=dict(color=GRIS, lw=0.8),
                        capprops=dict(color=GRIS, lw=0.8), boxprops=dict(lw=0))
    for boite, couleur in zip(boites["boxes"], [ORANGE, BLEU_CLAIR, BLEU_CLAIR]):
        boite.set_facecolor(couleur)
    for i, n in enumerate(notes):
        ax.text(np.median(n), i + 1.36, "médiane " + fr(np.median(n), 2), fontsize=7.5, ha="center")
    ax.set_yticks([1, 2, 3], [PROFILS_FR[p] + "\n(n = " + fr(len(n), 0) + ")" for p, n in zip(ordre, notes)],
                  fontsize=8)
    ax.tick_params(axis="y", length=0)
    ax.set_xlabel("note de Wilson (borne basse de la part d'avis positifs)")
    ax.set_ylim(0.5, 3.6)
    virgule(ax, "x")
    enregistrer(fig, "wilson_profil")


# prix et durée des jeux payants
def dessiner_prix_duree(df):
    payants = df[df["prix_usd"] > 0]
    correlation = payants["log_prix_usd"].corr(payants["log_hltb_main_hours"])
    fig, ax = plt.subplots(figsize=(LARGEUR, 3.0))
    hb = ax.hexbin(payants["hltb_main_hours"], payants["prix_usd"], xscale="log", yscale="log",
                   gridsize=45, cmap="Blues", mincnt=1, bins="log", lw=0.1, edgecolors="white")
    graduations_log(ax, [0.1, 1, 10, 100, 1000], "x")
    graduations_log(ax, [0.5, 1, 5, 10, 20, 50, 100], "y")
    ax.set_xlim(0.1, 1500)
    ax.set_ylim(0.4, 220)
    ax.set_xlabel("durée HLTB de l'histoire principale (h, échelle log)")
    ax.set_ylabel("prix ($, échelle log)")
    ax.text(0.98, 0.05, "corrélation (log) r = " + fr(correlation, 2), transform=ax.transAxes,
            ha="right", fontsize=8)
    barre = fig.colorbar(hb, ax=ax, pad=0.01, aspect=30)
    barre.set_label("nombre de jeux", fontsize=8)
    barre.set_ticks([1, 10, 100], labels=["1", "10", "100"])
    barre.ax.minorticks_off()
    barre.outline.set_visible(False)
    enregistrer(fig, "prix_duree")


if __name__ == "__main__":
    df = charger()
    corr = matrice_correlation(df)
    modele, coords, correlations = acp(df)
    liste_k, inerties, silhouettes = choisir_k(df)
    df = kmeans(df, 4)
    matrice_genre = discriminante_genre(df)
    matrice_profil = discriminante_profil(df)

    plt.rcParams.update(STYLE)
    dessiner_correlation(corr)
    dessiner_acp(modele, correlations)
    dessiner_choix_k(liste_k, inerties, silhouettes)
    dessiner_kmeans(df)
    dessiner_confusion(matrice_genre, matrice_profil)
    dessiner_ratio(df)
    dessiner_abandon_genre(df)
    dessiner_note_profil(df)
    dessiner_prix_duree(df)
    print("11 graphiques enregistres dans", DOSSIER)
