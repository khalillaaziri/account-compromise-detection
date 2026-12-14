PROJET : ACCOUNT COMPROMISE DETECTION Système intelligent de détection
des comptes potentiellement compromis
=======================================================================

Version du document : 1.0 Date de préparation : 11 décembre 2026
Environnement de développement : macOS, Anaconda, Jupyter Notebook et VS
Code

  --------------------------
  1. PRESENTATION GENERALE
  --------------------------

1.1 Contexte

Les systèmes d’information d’une entreprise produisent de nombreux
événements d’authentification. L’analyse de ces événements peut
permettre de repérer des comportements inhabituels : connexions à des
horaires atypiques, utilisation de nouvelles machines, accès à des
ressources inhabituelles ou fréquence anormale des authentifications.

Le projet “Account Compromise Detection” consiste à concevoir une
application de surveillance et d’analyse des événements
d’authentification. Elle utilisera des techniques de Machine Learning
pour identifier les sessions potentiellement malveillantes et attribuer
un niveau de risque aux événements observés.

L’application est destinée à servir d’outil d’aide à l’analyse pour un
administrateur ou un analyste en cybersécurité. Une alerte produite par
le système ne constitue pas, à elle seule, une preuve qu’un compte est
compromis. Une vérification humaine reste nécessaire.

1.2 Objectifs principaux

-   Importer et contrôler des journaux d’authentification au format CSV.
-   Comprendre et explorer les données.
-   Nettoyer et préparer les données.
-   Construire des caractéristiques comportementales (Feature
    Engineering).
-   Entraîner et comparer trois algorithmes :
    -   Random Forest : classification supervisée.
    -   XGBoost : classification supervisée.
    -   Isolation Forest : détection non supervisée d’anomalies.
-   Evaluer les modèles avec des métriques adaptées à la détection
    d’attaques.
-   Calculer un score de risque explicable pour les sessions.
-   Développer une interface graphique avec Streamlit.
-   Permettre l’export des résultats.
-   Conteneuriser l’application avec Docker.
-   Documenter le code et publier le projet sur GitHub, sans publier de
    données sensibles ou de fichiers volumineux non autorisés.

1.3 Périmètre et limites

Le dataset retenu est un jeu de données synthétique d’événements
d’authentification. Il permet de développer et tester une chaîne de
traitement et des modèles, mais ne représente pas nécessairement la
fréquence, la complexité ou la diversité des attaques d’une véritable
entreprise.

Les résultats obtenus sur ce dataset ne doivent donc pas être présentés
comme une garantie de performance en environnement réel. Les proportions
de classes et les comportements simulés doivent être décrits dans le
rapport.

Le dataset contient notamment des informations telles que l’horodatage,
l’identifiant utilisateur, le rôle, la machine source, le sous-réseau,
la machine destination, le résultat et le protocole d’authentification,
le type de connexion et des informations de labellisation.

Le dataset ne fournit pas nécessairement une géolocalisation précise. Le
projet ne doit donc pas prétendre détecter des changements de pays ou de
coordonnées GPS si ces informations ne sont pas réellement présentes.

Source du dataset :
https://www.kaggle.com/datasets/codewithdaniel1/synthetic-enterprise-auth-logs

Avant toute analyse, vérifier les colonnes et les types réellement
présents dans le fichier CSV téléchargé.

  ----------------------------
  2. ENVIRONNEMENT TECHNIQUE
  ----------------------------

2.1 Machine et outils

-   Système : macOS.
-   Gestionnaire d’environnements : Anaconda / Conda.
-   Environnement Conda actuel : account_datection.
-   Version Python visée : Python 3.11.
-   Analyse exploratoire et expérimentation : Jupyter Notebook.
-   Développement de l’application : Visual Studio Code.
-   Interface utilisateur : Streamlit.
-   Gestion de versions : Git et GitHub.
-   Conteneurisation : Docker Desktop, Dockerfile et Docker Compose.

IMPORTANT : le nom réel de l’environnement Conda créé est
“account_datection” (orthographe exacte). Le nom affiché dans Jupyter
peut être “Python (Account Detection)”. Ne pas confondre le nom de
l’environnement Conda et le nom affiché du kernel Jupyter.

2.2 Bibliothèques et versions observées

Versions affichées lors du test de l’environnement :

-   Pandas : 3.1.2
-   NumPy : 2.4.6
-   Scikit-learn : 1.9.1
-   XGBoost : 3.2.0
-   Streamlit : 1.68.0

Autres bibliothèques prévues :

-   Matplotlib : visualisations statistiques.
-   Seaborn : visualisations exploratoires.
-   Plotly : graphiques interactifs dans l’application.
-   Joblib : sauvegarde et chargement des modèles.
-   Imbalanced-learn : outils éventuels pour traiter un déséquilibre de
    classes.
-   IPykernel : connexion de l’environnement Conda à Jupyter.

Les versions indiquées sont celles observées sur la machine au moment du
test. Le fichier requirements.txt généré avec pip freeze sert à
enregistrer les versions exactes installées. Il devra être vérifié et
maintenu à jour.

2.3 Pourquoi plusieurs outils ?

Jupyter Notebook est utilisé pour expérimenter, visualiser les données,
comprendre les transformations et entraîner les modèles étape par étape.

VS Code est utilisé pour organiser le code Python réutilisable,
développer l’application Streamlit, écrire les tests et préparer Docker.

Streamlit fournit l’interface web sans imposer le développement séparé
d’un frontend JavaScript.

Docker permet d’emballer l’application et ses dépendances dans un
environnement reproductible.

Les notebooks ne seront pas exécutés directement comme moteur de
l’application. Le code validé dans les notebooks sera progressivement
déplacé dans des modules Python réutilisables situés dans le dossier
src/.

  --------------------------
  3. ARCHITECTURE GENERALE
  --------------------------

L’application est organisée en quatre couches logiques.

COUCHE 1 - INTERFACE UTILISATEUR Technologie : Streamlit

Responsabilités : - Afficher le tableau de bord. - Permettre
l’importation d’un fichier CSV. - Afficher les alertes et les sessions
suspectes. - Permettre la recherche et l’analyse d’un compte. - Afficher
les performances des modèles. - Permettre l’export des résultats.

COUCHE 2 - TRAITEMENT DES DONNEES Technologies : Python et Pandas

Responsabilités : - Vérifier le format et les colonnes du fichier. -
Nettoyer les données. - Convertir les dates et les types. - Construire
les caractéristiques comportementales. - Préparer les données pour les
modèles.

COUCHE 3 - MACHINE LEARNING Technologies : Scikit-learn et XGBoost

Responsabilités : - Charger les modèles entraînés. - Prédire les
événements avec Random Forest et XGBoost. - Détecter les anomalies avec
Isolation Forest. - Produire les scores nécessaires à l’analyse. -
Comparer les résultats et calculer les métriques.

COUCHE 4 - DONNEES ET ARTEFACTS Formats : CSV, fichiers de modèles et
rapports

Responsabilités : - Conserver le dataset brut localement. - Conserver
les données transformées si nécessaire. - Stocker les modèles
entraînés. - Enregistrer les résultats et les graphiques. - Fournir les
exemples de données utilisés pour les démonstrations.

FLUX GENERAL

1.  L’utilisateur importe un fichier CSV.
2.  Le système vérifie sa structure.
3.  Les données sont nettoyées et transformées.
4.  Les caractéristiques comportementales sont calculées.
5.  Les modèles produisent leurs prédictions ou scores d’anomalie.
6.  Le module de Risk Scoring établit un niveau de risque.
7.  Streamlit affiche les résultats et permet leur export.

Docker contiendra l’application et les dépendances nécessaires à son
exécution. Pour la première version, un seul conteneur Streamlit est
suffisant.

  ---------------------------
  4. STRUCTURE DES DOSSIERS
  ---------------------------

Le dossier principal du projet doit être placé sur le Bureau (Desktop) :

~/Desktop/account-compromise-detection/

Structure cible :

account-compromise-detection/ | |– data/ | |– raw/ | |
-- auth_logs.csv |   |-- processed/ |– samples/ | |– notebooks/ | |–
01_data_exploration.ipynb | |– 02_preprocessing.ipynb | |–
03_feature_engineering.ipynb | |– 04_model_training.ipynb |
-- 05_model_evaluation.ipynb | |-- src/ |   |-- __init__.py |   |-- data_loader.py |   |-- preprocessing.py |   |-- feature_engineering.py |   |-- model_loader.py |   |-- predict.py |   |-- risk_scoring.py |–
visualization.py | |– models/ | |– random_forest.pkl | |– xgboost.pkl |
|– isolation_forest.pkl |
-- metadata.json | |-- dashboard/ |   |-- app.py |– pages/ | |–
1_Data_Import.py | |– 2_Threat_Detection.py | |– 3_User_Analysis.py | |–
4_ML_Models.py |
-- 5_Reports.py | |-- tests/ |   |-- test_preprocessing.py |   |-- test_prediction.py |–
test_risk_scoring.py | |– reports/ |
-- figures/ | |-- requirements.txt |-- Dockerfile |-- docker-compose.yml |-- .gitignore–
README.txt

Les fichiers seront créés progressivement au fil des phases. Cette
structure est la cible d’organisation et ne signifie pas que tous les
fichiers doivent être créés immédiatement.

DESCRIPTION DES DOSSIERS

data/raw : Copie originale du dataset. Cette copie ne doit pas être
modifiée par les opérations de nettoyage.

data/processed : Données transformées et prêtes pour certaines étapes de
l’analyse ou du ML.

data/samples : Petits fichiers d’exemple destinés aux tests et aux
démonstrations.

notebooks : Notebooks Jupyter utilisés pour l’exploration, la
préparation, l’entraînement et l’évaluation.

src : Code Python réutilisable par les notebooks, les tests et
l’application.

models : Modèles entraînés et métadonnées nécessaires à leur
utilisation.

dashboard : Application Streamlit et pages de navigation.

tests : Tests automatiques des fonctions importantes.

reports : Graphiques, tableaux de résultats et éléments utiles au
rapport final.

  --------------------------------
  5. METHODOLOGIE DE REALISATION
  --------------------------------

PHASE 1 - ENVIRONNEMENT ET ORGANISATION

Objectifs : - Créer et vérifier l’environnement Conda. - Vérifier Python
et les bibliothèques. - Configurer le kernel Jupyter. - Créer
l’arborescence du projet sur le Desktop. - Ouvrir le dossier dans VS
Code. - Initialiser Git.

Livrable : Un environnement de travail fonctionnel et une structure de
projet propre.

PHASE 2 - DATA UNDERSTANDING ET EXPLORATION

Notebook : 01_data_exploration.ipynb

Travaux : - Charger le dataset. - Vérifier les dimensions et les
colonnes. - Examiner les types de données. - Identifier les valeurs
manquantes et les doublons. - Etudier les variables numériques et
catégorielles. - Examiner la distribution de la cible is_malicious. -
Analyser les connexions par utilisateur, heure, machine et
sous-réseau. - Produire des graphiques et formuler des observations.

Questions à traiter : - Quels types d’événements sont présents ? -
Quelle est la proportion des événements malveillants ? - Quels
utilisateurs et machines sont les plus actifs ? - Quelles différences
apparaissent entre événements bénins et malveillants ? - Les données
sont-elles déséquilibrées ?

Livrable : Un notebook documenté avec des graphiques et des conclusions.

PHASE 3 - PREPROCESSING ET FEATURE ENGINEERING

Notebooks : - 02_preprocessing.ipynb - 03_feature_engineering.ipynb

Travaux : - Traiter les valeurs manquantes. - Corriger les types de
données. - Traiter les doublons selon leur signification. - Encoder les
variables catégorielles. - Préparer les variables numériques. - Extraire
l’heure, le jour et d’autres informations temporelles. - Calculer des
fréquences de connexion sur des fenêtres temporelles. - Identifier les
nouvelles machines ou nouveaux sous-réseaux pour un utilisateur. -
Calculer des indicateurs d’échecs d’authentification. - Construire les
jeux d’entraînement, de validation et de test.

REGLE IMPORTANTE SUR LE TEMPS

Les données sont des événements horodatés. Il faut les trier
chronologiquement et éviter qu’une caractéristique calculée pour un
événement utilise des événements futurs.

Une séparation chronologique entre entraînement et test est préférable à
une séparation aléatoire simple pour mesurer la capacité du système à
analyser des événements ultérieurs.

PREVENTION DE LA FUITE DE DONNEES

La cible is_malicious sert à construire y et ne doit jamais être
utilisée comme variable explicative X.

Les colonnes attack_chain_id et mitre_technique ne doivent pas être
utilisées comme variables explicatives si elles révèlent directement
l’attaque ou son étiquetage. Les identifiants techniques tels que
event_id doivent également être examinés et généralement exclus des
caractéristiques.

Il faut vérifier toutes les colonnes réelles avant de définir X et y.

Livrable : Un pipeline de préparation reproductible et un jeu de données
adapté à l’entraînement.

PHASE 4 - ENTRAINEMENT DES MODELES

Notebook : 04_model_training.ipynb

A. Random Forest - Modèle supervisé de classification. - Apprentissage à
partir des événements étiquetés. - Enregistrement du modèle entraîné.

B. XGBoost - Modèle supervisé de classification par gradient boosting. -
Comparaison avec Random Forest. - Enregistrement du modèle entraîné.

C. Isolation Forest - Modèle non supervisé de détection d’anomalies. -
Entraînement sans fournir la colonne is_malicious au modèle. - Analyse
des scores d’anomalie. - Comparaison des anomalies détectées avec les
labels disponibles.

Les trois modèles n’ont pas exactement le même objectif ni le même mode
d’apprentissage. Leur comparaison doit tenir compte de cette différence.

Livrable : Trois modèles sauvegardés et une description de leur
configuration.

PHASE 5 - EVALUATION ET SCORE DE RISQUE

Notebook : 05_model_evaluation.ipynb

Métriques prévues : - Accuracy : proportion de prédictions correctes. -
Precision : part des alertes positives qui sont réellement positives. -
Recall : part des événements malveillants effectivement détectés. -
F1-score : compromis entre Precision et Recall. - Matrice de confusion :
détail des bonnes et mauvaises prédictions. - Courbe Precision-Recall et
PR-AUC lorsque cela est pertinent.

En cybersécurité, le Recall des événements malveillants est important,
car un événement malveillant manqué peut représenter un risque. La
Precision est également importante pour limiter les fausses alertes.

RISK SCORING

Le score de risque combine des signaux disponibles, par exemple : -
Résultats ou probabilités des modèles supervisés. - Score d’anomalie
d’Isolation Forest. - Horaire inhabituel. - Nouvelle machine ou nouveau
sous-réseau. - Fréquence inhabituelle. - Echecs d’authentification
répétés.

Les poids et seuils seront justifiés par les résultats expérimentaux et
l’analyse de validation. Un score de 0 à 100 est un indicateur de
priorité, pas nécessairement une probabilité statistique de
compromission.

Livrable : Comparaison des modèles, analyse des erreurs et module de
score de risque.

PHASE 6 - CONSTRUCTION DU CODE PYTHON REUTILISABLE

Transformer le code validé dans les notebooks en fonctions
réutilisables.

Rôle des modules :

data_loader.py : Chargement et validation du fichier d’entrée.

preprocessing.py : Nettoyage et transformations des données.

feature_engineering.py : Construction des caractéristiques
comportementales.

model_loader.py : Chargement des modèles et de leurs métadonnées.

predict.py : Exécution des prédictions et détection des anomalies.

risk_scoring.py : Calcul et explication du score de risque.

visualization.py : Fonctions de préparation des graphiques si elles sont
partagées.

Les transformations appliquées aux données importées dans l’application
doivent être cohérentes avec celles utilisées pendant l’entraînement.
Les encodeurs, colonnes attendues, paramètres et autres objets
nécessaires doivent être sauvegardés avec le modèle ou dans ses
métadonnées.

Livrable : Un moteur Python indépendant de l’interface Streamlit.

PHASE 7 - APPLICATION STREAMLIT

Fichier principal : dashboard/app.py

Pages prévues :

1.  Dashboard
    -   Nombre d’événements analysés.
    -   Nombre de comptes concernés.
    -   Répartition des risques.
    -   Evolution des connexions.
    -   Résumé des alertes.
2.  Data Import
    -   Importation d’un CSV.
    -   Vérification des colonnes attendues.
    -   Aperçu des données.
    -   Messages d’erreur compréhensibles.
    -   Lancement de l’analyse.
3.  Threat Detection
    -   Tableau des sessions suspectes.
    -   Filtres par utilisateur, date et niveau de risque.
    -   Détails d’une alerte.
    -   Raisons expliquant le signalement.
4.  User Analysis
    -   Recherche d’un utilisateur.
    -   Historique des connexions.
    -   Machines et sous-réseaux utilisés.
    -   Horaires et fréquences observés.
    -   Sessions signalées.
5.  ML Models
    -   Comparaison des métriques.
    -   Matrices de confusion.
    -   Courbes d’évaluation.
    -   Importance des variables pour les modèles qui la fournissent.
6.  Reports
    -   Export CSV des résultats.
    -   Synthèse de l’analyse.
    -   Téléchargement des tableaux ou rapports disponibles.

L’interface doit afficher les limites des résultats et ne pas présenter
une alerte comme une preuve certaine de compromission.

Livrable : Application Streamlit fonctionnelle et testée localement.

PHASE 8 - TESTS ET DOCKER

Tests : - Vérifier les colonnes et formats des fichiers importés. -
Tester les fonctions de nettoyage. - Tester les transformations
temporelles. - Vérifier le chargement des modèles. - Vérifier les
prédictions. - Vérifier le calcul des scores. - Tester les cas d’erreur
et les fichiers invalides.

Docker : - Préparer requirements.txt. - Créer un Dockerfile. - Créer
docker-compose.yml si utile. - Construire l’image. - Démarrer
l’application dans le conteneur. - Tester l’import et l’analyse depuis
l’interface. - Vérifier la conservation des fichiers nécessaires au
moyen de volumes lorsque cela est requis.

L’application doit d’abord fonctionner correctement en local avant
d’être conteneurisée.

Livrable : Application exécutée dans Docker et procédure de lancement
documentée.

PHASE 9 - GITHUB, DOCUMENTATION ET PRESENTATION

-   Nettoyer le repository.
-   Vérifier .gitignore.
-   Ajouter README et instructions d’installation.
-   Ajouter des captures d’écran de l’application.
-   Documenter les choix techniques et les résultats.
-   Préparer la démonstration.
-   Finaliser le rapport universitaire.

Ne pas publier le dataset complet, des données privées, des secrets, des
clés API ou des fichiers de grande taille sans autorisation. Le dépôt
doit contenir le code et les éléments nécessaires à sa compréhension,
pas des informations confidentielles.

  ----------------------------------------
  6. PRINCIPES DE QUALITE ET DE SECURITE
  ----------------------------------------

1.  Reproductibilité Conserver les versions des bibliothèques, les
    paramètres des modèles, les graines aléatoires lorsque cela est
    pertinent et les étapes de traitement.

2.  Séparation des responsabilités L’interface ne doit pas contenir
    toute la logique de Machine Learning. Les traitements doivent être
    regroupés dans src/.

3.  Prévention de la fuite de données Ne jamais inclure la cible ou des
    colonnes révélant directement le label parmi les variables d’entrée
    du modèle.

4.  Respect de la chronologie Calculer les caractéristiques
    comportementales avec les événements disponibles au moment de la
    session analysée.

5.  Evaluation adaptée Ne pas se limiter à Accuracy. Examiner Recall,
    Precision, F1-score, matrice de confusion et les faux positifs.

6.  Explicabilité Pour chaque alerte, afficher autant que possible les
    signaux qui ont contribué au niveau de risque.

7.  Sécurité des données Ne pas publier de données sensibles. Valider
    les fichiers importés et éviter d’exécuter du contenu fourni par un
    utilisateur.

8.  Limites des modèles Un modèle peut se tromper. Les résultats doivent
    être interprétés comme des indications destinées à soutenir une
    investigation.

  -----------------------
  7. PLANNING INDICATIF
  -----------------------

Semaine 1 : - Vérification de l’environnement. - Organisation du
projet. - Chargement et exploration du dataset.

Semaine 2 : - Nettoyage. - Feature Engineering. - Préparation des
données et séparation temporelle.

Semaine 3 : - Entraînement Random Forest, XGBoost et Isolation Forest. -
Evaluation et comparaison. - Risk Scoring.

Semaine 4 : - Refactorisation en modules Python. - Développement de
l’application Streamlit. - Intégration des modèles et des résultats.

Semaine 5 : - Tests. - Docker. - GitHub. - Documentation et
présentation.

Ce planning est indicatif. La durée réelle dépendra des résultats, des
difficultés rencontrées et du niveau de finition attendu.

  ---------------------
  8. COMMANDES UTILES
  ---------------------

Activer l’environnement Conda :

conda activate account_datection

Vérifier Python :

which python python –version

Lancer Jupyter Notebook :

jupyter notebook

Lancer JupyterLab si installé :

jupyter lab

Ouvrir le dossier courant dans VS Code :

code .

Enregistrer les dépendances :

pip freeze > requirements.txt

Lancer Streamlit (depuis la racine du projet, lorsque l’application
existe) :

streamlit run dashboard/app.py

Vérifier les environnements Conda :

conda info –envs

  ---------------------------
  9. ETAT INITIAL DU PROJET
  ---------------------------

A la date de préparation de ce document :

-   L’environnement Conda “account_datection” est activable.
-   Le kernel Jupyter a été installé.
-   Les bibliothèques principales ont été testées.
-   Une erreur de chargement XGBoost liée à OpenMP sur macOS a été
    corrigée par l’installation de libomp.
-   Le dossier de projet est prévu sur le Desktop :
    ~/Desktop/account-compromise-detection/
-   Les versions observées sont : Pandas 3.1.2 NumPy 2.4.6 Scikit-learn
    1.9.1 XGBoost 3.2.0 Streamlit 1.68.0

Les étapes suivantes consistent à vérifier l’arborescence réelle, placer
le dataset dans data/raw/, puis commencer le notebook d’exploration.

  ---------------------
  10. PROCHAINE ETAPE
  ---------------------

Avant de commencer le Machine Learning :

1.  Vérifier que le dataset CSV est bien téléchargé.
2.  Placer une copie originale dans data/raw/.
3.  Ne pas modifier le fichier brut.
4.  Créer notebooks/01_data_exploration.ipynb.
5.  Charger le CSV avec Pandas.
6.  Examiner les dimensions, colonnes, types, valeurs manquantes et
    labels.
7.  Valider les observations avant de passer au preprocessing.

La progression doit se faire étape par étape. Chaque phase doit être
comprise, exécutée, vérifiée et documentée avant de passer à la
suivante.

FIN DU DOCUMENT
