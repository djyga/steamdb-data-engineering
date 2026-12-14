from acp import acp, graphiques_acp
from clean_data import charger, matrice_correlation
from evaluation import *
from k_means import choisir_k, kmeans

if __name__ == "__main__":
    # clean_data
    df = charger()
    print(df.shape)
    #matrice_correlation(df)

    # acp
    modele, coords, correlations = acp(df)
    graphiques_acp(modele, correlations)

    # k_means
    choisir_k(df)
    df = kmeans(df, 4)

    # Exploitation des données
    discriminante_genre(df)
    discriminante_profil(df)
    abandon_par_genre(df)
    note_par_profil(df)
    prix_et_duree(df)
    cout_par_heure(df)