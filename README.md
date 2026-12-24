# XREF-BOUKILI

## VoltPlan · PFE CFO/CFA

**Sujet proposé** — Conception et évaluation d’un assistant local d’audit des nomenclatures électriques et d’équilibrage des départs monophasés par apprentissage supervisé et optimisation discrète.

Prototype de recherche pour bureau d’études. Le moteur Python garde les données en local. Aucune clé IA ni inscription. Les familles sont proposées par un modèle statistique entraîné sur 60 exemples synthétiques. Le calcul électrique utilise des hypothèses explicites. La proposition de phases est obtenue par optimisation sous contraintes. L’atelier Academy reprend les données du tableau pour une prédiction de courant avec correction.

## Démarrage

Windows 10/11 avec Python 3.12 64 bits et lanceur py. Décompresser, ouvrir Setup-Windows.cmd une première fois avec accès Internet pour les dépendances. Attendre le démarrage, puis ouvrir http://127.0.0.1:8765 dans son navigateur. Ensuite Lancer.cmd suffit. Ctrl+C arrête le serveur. Scripts Windows préparés mais non exécutés dans l’environnement Linux.

Sous Linux ou macOS avec Python 3.12, depuis le dossier des sources, exécuter les commandes suivantes.

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest -v
python benchmark.py
python -m uvicorn app:app --host 127.0.0.1 --port 8765
```

Le serveur fournit également une documentation API sur /docs. Ne pas exposer sur Internet. Le service n’a pas de comptes ni de contrôle d’accès. La revue est conservée en mémoire du navigateur jusqu’au rechargement ou au prochain import. Exporter le rapport avant de quitter. Le rapport contient les libellés du dossier.

## Scénario de soutenance en cinq minutes

1. Montrer la surcharge relative de L1 sur TD-01 et demander si les trois phases peuvent être rapprochées sans toucher à la baie ni à la centrale incendie.
2. Comparer les barres et les trois mouvements. Distinguer pic de courant et consommation énergétique.
3. Dans Modifier les entrées, retirer une puissance. Vérifier le rejet de la ligne, corriger puis passer un départ de oui à non. Observer la nouvelle solution.
4. Dans Revue IA expliquer l’abstention sur X41. Montrer l’erreur réelle sur « Onduleur informatique » dans RESULTATS.md. Choisir les familles manuellement et exporter un classeur de travail.
5. Dans Atelier Academy passer à un départ triphasé. Prédire le courant, vérifier puis expliquer pourquoi le courant ne se calcule pas comme en mono.

## Format d’entrée

Télécharger le modèle CSV ou utiliser data/demo.csv. UTF-8 avec point-virgule. Point ou virgule pour les décimales. Une ligne par circuit et un seul scénario de tension simple commun. Limite de 150 lignes et 10 tableaux. Pas de composantes continues, de circuits biphasés ou de groupes liés. Les identifiants doivent rester cohérents, y compris la casse.

|Colonne|Valeur|
|---|---|
|tableau, circuit|Couple unique|
|designation|Libellé libre commençant par une lettre ou un chiffre|
|quantite|Entier positif|
|puissance_W|Puissance active absorbée unitaire en watts|
|fp|Facteur de puissance de 0,01 à 1 pour cette interface|
|k|Coefficient de demande fourni par l’utilisateur, strictement positif et au plus égal à 1|
|phase|L1, L2, L3 ou 3P|
|mobile|oui ou non, toujours non pour 3P|

Les limites de saisie sont techniques, sans portée normative. L’import actuel est CSV, l’export Excel est un classeur de résultats figés. Un export AutoCAD, BIM ou Excel exige une conversion vers ce schéma. Aucune interaction directe avec Caneco, AutoCAD ou Revit.

## Architecture et vérifications

- engine.py regroupe le modèle TF-IDF, la validation, les calculs et le programme linéaire en nombres entiers. Paramétrer les exemples dans data/training.csv. Les seuils doivent être étudiés avant validation terrain.
- app.py sert les pages et les routes FastAPI. Le serveur recalcule le rapport pour empêcher les incohérences de phase. Les propositions non prouvées conservent l’existant si le premier solveur atteint sa limite.
- static contient l’interface sans dépendance externe. test_engine.py couvre les calculs et l’API. benchmark.py reconstruit RESULTATS.md. Le test navigateur optionnel utilise Node, Playwright et Chromium. Installer playwright localement avec npm install --no-save playwright puis renseigner CHROME si le binaire Chromium n’est pas dans /usr/bin/chromium. Avec le serveur actif, lancer node browser.cjs.
- ANALYSE-PFE.md décrit les hypothèses, les références, le protocole terrain et les limites. Le projet ne fournit aucun visa technique.
- Le workflow GitHub Actions est fourni pour le dépôt de sources. GitHub Pages seul ne peut pas exécuter ce serveur Python. Conserver le dépôt privé tant que les droits et données du PFE n’ont pas été vérifiés.

## Travaux de recherche restants

Tester sur des dossiers anonymisés, documenter les exigences marocaines avec l’encadrant, comparer les temps et erreurs avec le processus manuel, mesurer les faux positifs sur bâtiments non vus, tracer les versions des décisions et ajouter une intégration métier après confirmation des licences. Aucun résultat sur chantier n’est revendiqué.
