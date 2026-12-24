# Expérience reproductible · données synthétiques uniquement

Corpus distinct de celui de l’entraînement, construit pour ce prototype. Aucun essai sur un dossier professionnel. Des expressions proches existent dans les deux corpus. Cette expérience n’est pas une estimation de généralisation réelle.

- Couverture dans le périmètre · 17/25
- Suggestions correctes parmi les propositions dans le périmètre · 17/17
- Macro-F1 sur les cinq familles, refus inclus dans les faux négatifs · 0.806
- Refus hors périmètre · 6/7

Un score élevé peut accompagner une erreur. Le contrôle humain est obligatoire avant toute exploitation.

## Comparaison électrique

|Tableau|Avant A|Glouton A|Solveur A|Changements|
|---|---:|---:|---:|---:|
|TD-01|27.005|16.258|15.715|3|
|TD-02|9.868|6.957|6.957|1|

Le glouton place chaque départ mobile par courant décroissant sur la phase la moins chargée. Un pic plus faible ne démontre aucune économie de kWh. Le test test_exact énumère les affectations sur ces deux tableaux.

## Prédictions

|Texte|Attendu|IA|Score indicatif|
|---|---|---|---|
|Éclairage réception|Éclairage|Éclairage|85|
|Projecteurs LED terrasse|Éclairage|Éclairage|74|
|Réglette réserve|Éclairage|Abstention|46|
|Suspensions décoratives|Éclairage|Abstention|36|
|Luminaires cour|Éclairage|Éclairage|77|
|Prise de courant 16 A|Prises|Prises|84|
|PC salle formation|Prises|Abstention|29|
|Bloc prises ménage|Prises|Prises|83|
|Socles muraux|Prises|Prises|60|
|Prises cuisine|Prises|Prises|95|
|Climatiseur archives|CVC|CVC|88|
|Ventilation sanitaires|CVC|CVC|74|
|Extracteur toiture|CVC|CVC|73|
|Unité intérieure cassette|CVC|Abstention|41|
|VMC local technique|CVC|Abstention|41|
|Switch informatique étage|Réseau CFA|Réseau CFA|92|
|Baie VDI étage 4|Réseau CFA|Réseau CFA|83|
|Serveur sauvegarde|Réseau CFA|Abstention|55|
|Point accès sans fil|Réseau CFA|Abstention|44|
|Routeur télécom|Réseau CFA|Réseau CFA|60|
|Centrale incendie annexe|Sécurité CFA|Sécurité CFA|89|
|Contrôle accès parking|Sécurité CFA|Abstention|52|
|Détection intrusion|Sécurité CFA|Sécurité CFA|68|
|Alarme local gaz|Sécurité CFA|Sécurité CFA|69|
|Caméra vidéosurveillance extérieure|Sécurité CFA|Sécurité CFA|78|
|Ascenseur 630 kg|Hors domaine|Abstention|45|
|Four cuisine|Hors domaine|Abstention|30|
|Pompe arrosage|Hors domaine|Abstention|42|
|X56|Hors domaine|Abstention|22|
|Départ à confirmer|Hors domaine|Abstention|34|
|Onduleur informatique|Hors domaine|Réseau CFA|76|
|Éclairage ou prises à préciser|Hors domaine|Abstention|51|
