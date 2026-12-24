# VoltPlan • Étude de faisabilité pour un PFE CFO/CFA au Maroc

## Question de recherche

Sur des nomenclatures hétérogènes, une classification assistée avec possibilité de refus et une affectation discrète des départs peuvent-elles réduire le temps de revue et le courant maximal estimé sans masquer de données manquantes ni déplacer de départ verrouillé ?

## Choix de périmètre

|Option|Apport attendu|Dépendance critique|Décision|
|---|---|---|---|
|Continuer le LMS seul|Formation Python|Évaluation pédagogique longitudinale|Reprendre les exercices de prédiction et l’explication|
|Générer des prescriptions de protection par IA|Assistance au choix|Icc, courbes, régime de neutre, sélectivité, textes applicables et responsabilité|Exclu du prototype|
|Traiter directement des fichiers DWG et Revit|Réduction des ressaisies|Licences, versions, maquettes contractuelles|Commencer par un export tabulaire|
|Auditer des départs et comparer des scénarios|Effet reproductible sur des données contrôlées|Schéma de données fiable et règles d’affectation explicites|Retenu|

Le produit s’intercale entre une nomenclature de conception et une vérification par l’ingénieur. Excel et Power Query constituent une référence pour le nettoyage. Les logiciels de calcul BT comme Caneco restent des références métier pour les vérifications électriques. Revit et AutoCAD fournissent des données de conception. La valeur à tester est la traçabilité de la chaîne import → revue → comparaison → rapport, avec justification des refus. Cette analyse fonctionnelle ne mesure ni part de marché, ni gain financier, ni exclusivité commerciale.

## Répartition des responsabilités

1. Les règles identifient les doublons, données absentes, domaines physiques invalides et contraintes incohérentes. Rejet du lot entier en cas de ligne invalide, sans extrapolation.
2. L’apprentissage supervisé propose des familles à partir des seuls libellés. Les mots similaires ne prouvent pas la destination électrique. Un refus est préférable à une proposition fragile. La famille ne fixe ni puissance, ni facteur de simultanéité, ni mobilité.
3. Un solveur mathématique compare des scénarios. Les charges fixes et triphasées ne sont jamais réaffectées. Un tableau est traité séparément. Le calcul est une aide de pré-étude.
4. L’ingénieur contrôle les hypothèses, confirme les familles, vérifie les contraintes d’exploitation et conserve la décision. Aucune commande sur un équipement, aucune écriture CAO.
5. La composante Academy transforme le dossier affiché en exercice corrigé pour expliquer la méthode au jury.

## Hypothèses et risques

Une ligne représente une charge agrégée indivisible, quantité entière et puissance active unitaire absorbée en W. Coefficient de demande k entre 0 et 1 fourni par le concepteur. Pas d’application automatique d’un second coefficient global. Une alimentation de baie CFA est comptée côté secteur. Ne jamais additionner une charge terminale PoE déjà incluse dans sa baie. Les liaisons de données ne constituent pas des circuits de puissance.

Modèle alternatif sinusoïdal à fréquence commune, FP positif, charges triphasées équilibrées. U entre phases = √3 fois U simple. Pour un départ, P = q × W × k. I mono = P / (U × FP). I par phase triphasé = P / (3 × U × FP). Exemple à 230 V simples et FP 1, 2 300 W mono ou 6 900 W triphasé donnent 10 A par phase concernée. Les modules de courants sont additionnés comme majorant conservateur sous ces hypothèses. Ce ne sont pas des mesures ni une somme vectorielle. Pas de calcul de neutre, d’harmoniques, d’appels de courant, de chute de tension, de câbles ou de protections. Le déséquilibre affiché concerne les charges estimées et non la composante inverse de la tension.

Pour chaque tableau, x(i,p) binaire indique la phase du départ mobile i. La somme sur p vaut 1. Pour chaque phase, charge fixe + somme I(i)x(i,p) ≤ t. Minimiser t puis, à pic minimal, minimiser les changements. Comparer à l’existant et à une heuristique gloutonne. L’optimum ne vaut que pour ce modèle. Un optimum du pic ne garantit pas le minimum de l’écart entre phases. Des liaisons mécaniques, sources secourues ou contraintes de neutre partagé imposent une validation métier et le verrouillage des départs concernés. Ne jamais utiliser la proposition comme consigne de travaux.

## Validation à organiser avec l’encadrant

- Obtenir l’autorisation d’utiliser des exports anonymisés. Séparer les dossiers par bâtiment entre apprentissage et test. Éviter qu’un même libellé normalisé figure des deux côtés.
- Faire annoter chaque famille par deux ingénieurs, puis arbitrer les désaccords. Comparer règles lexicales et modèle sur macro-F1, couverture, erreurs parmi les réponses et refus sur libellés hors domaine.
- Comparer manuellement, par algorithme glouton et par optimisation exacte sur les mêmes charges. Mesurer pic initial et final, changements, contraintes violées, temps, taux de résolutions certifiées optimales. Vérifier par énumération sur petits tableaux.
- Faire deux essais croisés avec ordre aléatoire, tableur seul puis assistance et ordre inverse, sur dossiers de difficulté similaire. Chronométrer import, corrections et revue jusqu’à un rapport accepté. Publier médianes, dispersion et cas d’échec. Estimer le gain = temps de référence moins temps assisté, en incluant la reprise des erreurs.
- Entretiens à mener avec bureaux d’études marocains sur formats, confidentialité, exigences de livraison, coût de reprise. Aucune promesse chiffrée avant campagne.
- Extension de recherche possible avec données temporelles et optimisation multi-scénarios. Ne pas prétendre prédire la consommation sans historique.

## Sources à consulter et périmètre documentaire

- https://www.electrical-installation.org/enwiki/Definition_of_reactive_power — puissances et déphasage
- https://www.electrical-installation.org/enwiki/Estimation_of_actual_maximum_kVA_demand — demande et simultanéité
- https://docs.scipy.org/doc/scipy/reference/generated/scipy.optimize.milp.html — optimisation mixte
- https://scikit-learn.org/stable/modules/feature_extraction.html#text-feature-extraction — représentation des libellés
- https://scikit-learn.org/stable/modules/calibration.html — limites des scores
- https://www.imanor.gov.ma/ et https://webstore.iec.ch/ — identifier les textes marocains et publications IEC. Les textes français AFNOR ne s’appliquent pas automatiquement au Maroc. Vérifier les éditions et le marché avec le responsable technique.
