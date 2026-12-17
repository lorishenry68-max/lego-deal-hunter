
def analyser_annonce(prix_achat, prix_revente, frais=0):
    benefice = prix_revente - prix_achat - frais

    print("PRIX D'ACHAT :", prix_achat, "€")
    print("PRIX DE REVENTE ESTIMÉ :", prix_revente, "€")
    print("FRAIS :", frais, "€")
    print("BÉNÉFICE NET ESTIMÉ :", round(benefice, 2), "€")

    if benefice >= 20:
        print("BONNE AFFAIRE")
    else:
        print("PAS ASSEZ RENTABLE")


if __name__ == "__main__":
    analyser_annonce(
        prix_achat=30,
        prix_revente=65,
        frais=5
    )
