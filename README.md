# Netflix DataOps Lab

Reproduire le pipeline DataOps Netflix avec **dbt + Great Expectations**.

## Scénario
Tu es data engineer chez Netflix. Ton pipeline de recommandations renvoie des nulls
depuis 30 minutes. Des utilisateurs voient du contenu aléatoire.
**Objectif : détecter, localiser et corriger le bug en 3 étapes.**

---

## Installation (une seule fois)

```bash
# 1. Créer et activer l'environnement virtuel
python -m venv dataops-lab
source dataops-lab/bin/activate      # Mac/Linux
# dataops-lab\Scripts\activate       # Windows

# 2. Installer les dépendances
pip install dbt-duckdb great-expectations pandas duckdb

# 3. Vérifier
dbt --version
great_expectations --version
```

---

## Lancer le lab

```bash
# Depuis le dossier netflix-dataops-lab/

# Charger les données sources
cd netflix_pipeline
dbt seed

# Exécuter les modèles (avec le bug)
dbt run

# Retourner à la racine
cd ..

# --- ÉTAPE 1 : Détection ---
python validate_pipeline.py
# → Résultat attendu : ÉCHEC sur user_id (2 nulls détectés)

# --- ÉTAPE 2 : Localisation ---
cd netflix_pipeline
dbt docs generate && dbt docs serve
# → Ouvrir http://localhost:8080 > Lineage Graph
# → Identifier stg_user_events comme source du bug
cd ..

# --- ÉTAPE 3 : Correction ---
# Éditer models/staging/stg_user_events.sql
# Décommenter la ligne WHERE user_id IS NOT NULL
# Puis relancer :
cd netflix_pipeline
dbt run --select stg_user_events+
dbt test --select stg_user_events+
cd ..

# Re-valider
python validate_pipeline.py
# → Résultat attendu : TOUS LES TESTS PASSENT

# Vérifier le résultat final
python check_results.py
```

---

## Structure du projet

```
netflix-dataops-lab/
├── README.md
├── validate_pipeline.py       ← Great Expectations (étape 1)
├── check_results.py           ← Vérification finale
└── netflix_pipeline/
    ├── dbt_project.yml
    ├── seeds/
    │   └── raw_user_events.csv    ← Données avec nulls (bug simulé)
    ├── models/
    │   ├── staging/
    │   │   ├── stg_user_events.sql    ← Modèle à corriger
    │   │   └── schema.yml
    │   └── recommendations.sql        ← Modèle final
    └── tests/
        └── assert_no_null_user_id.sql ← Test custom
```
