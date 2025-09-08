# Scraper de Films Pathé Cinema

Un script Python modulaire et documenté pour scraper les données de films depuis le site Pathé Cinema et d'autres sites similaires.

## 🎯 Fonctionnalités

- **Scraping flexible** : Supporte les URLs et fichiers HTML locaux
- **Configuration par schéma JSON** : Définit facilement les sélecteurs CSS
- **Exports multiples** : CSV, JSON, Excel
- **Logging complet** : Suivi détaillé des opérations
- **Nettoyage automatique** : Traitement intelligent des données extraites
- **Gestion d'erreurs robuste** : Messages clairs et récupération d'erreurs

## 📋 Données extraites

- **Titre** du film
- **Genre** cinématographique  
- **Durée** de projection
- **Date** de projection
- **Public** cible/classification
- **Réalisateur** (optionnel)
- **Acteurs** (optionnel)
- **Synopsis** (optionnel)
- **Horaires** de séances
- **Prix** des places

## 🛠️ Installation

### Prérequis
- Python 3.8 ou supérieur
- pip (gestionnaire de paquets Python)

### Installation des dépendances
```bash
pip install -r requirements.txt
```

### Structure du projet
```
pathe-scraper/
├── main.py                 # Script principal
├── scraper.py             # Module de scraping
├── utils.py               # Fonctions utilitaires
├── schema_films.json      # Schéma des sélecteurs CSS
├── requirements.txt       # Dépendances
└── README.md             # Documentation
```

## 🚀 Utilisation

### Mode URL (recommandé)
```bash
python main.py --url "https://www.pathe.ci/fr/cinemas/cinema-pathe-cap-sud" --schema schema_films.json --output films.csv
```

### Mode fichier local
```bash
python main.py --file "pathe_page.html" --schema schema_films.json --output films.json --format json
```

### Avec options avancées
```bash
python main.py \
  --url "https://www.pathe.ci/fr/cinemas/cinema-pathe-cap-sud" \
  --schema schema_films.json \
  --output films.xlsx \
  --format excel \
  --log-level DEBUG \
  --timeout 15
```

## ⚙️ Arguments de ligne de commande

| Argument | Type | Requis | Description |
|----------|------|--------|-------------|
| `--url` | str | Oui* | URL de la page à scraper |
| `--file` | str | Oui* | Chemin vers fichier HTML local |
| `--schema` | str | Oui | Chemin vers le fichier de schéma JSON |
| `--output` | str | Oui | Nom du fichier de sortie |
| `--format` | str | Non | Format d'export (csv, json, excel) |
| `--log-level` | str | Non | Niveau de logging (DEBUG, INFO, WARNING, ERROR) |
| `--timeout` | int | Non | Timeout HTTP en secondes (défaut: 10) |

*\*Un seul des deux arguments `--url` ou `--file` est requis*

## 📝 Configuration du schéma

Le fichier `schema_films.json` définit les sélecteurs CSS pour extraire chaque champ :

```json
{
  "title": "h3.movie-title, .film-title",
  "genre": ".movie-genre, .film-genre",
  "duration": ".movie-duration, .film-duration",
  "date": ".movie-date, .projection-date",
  "audience": ".movie-rating, .age-rating"
}
```

### Sélecteurs multiples
Utilisez des virgules pour définir plusieurs sélecteurs de fallback :
```json
{
  "title": ".primary-title, .secondary-title, h1, h2"
}
```

## 📊 Formats d'export

### CSV
```bash
--format csv --output films.csv
```
Format tabulaire, idéal pour Excel et analyses de données.

### JSON
```bash
--format json --output films.json
```
Format structuré, idéal pour les APIs et traitement programmatique.

### Excel
```bash
--format excel --output films.xlsx
```
Format Excel natif avec formatage automatique.

## 🔧 Personnalisation

### Adapter pour un autre site

1. **Analyser la structure HTML** du site cible
2. **Modifier le schéma JSON** avec les nouveaux sélecteurs
3. **Tester avec un fichier HTML local** avant scraping live

### Ajouter de nouveaux champs

1. Ajouter le champ au schéma JSON :
```json
{
  "new_field": ".selector-for-new-field"
}
```

2. Optionnellement, ajouter un traitement spécifique dans `utils.py`

### Exemple d'adaptation pour Gaumont
```json
{
  "title": ".movie-title-gaumont",
  "genre": ".genre-gaumont", 
  "duration": ".duration-gaumont"
}
```

## 🚨 Gestion d'erreurs

Le script gère automatiquement :
- **Pages inaccessibles** : Timeout, erreurs HTTP
- **Sélecteurs manquants** : Champs vides au lieu d'erreurs
- **Fichiers corrompus** : Messages d'erreur explicites
- **Formats invalides** : Validation des arguments

## 📋 Logging

Niveaux de logging disponibles :
- **DEBUG** : Détails complets de chaque opération
- **INFO** : Informations principales (défaut)
- **WARNING** : Avertissements et problèmes mineurs
- **ERROR** : Erreurs critiques seulement

## 🔄 Extension future

Le script est conçu pour être facilement extensible :
- **Support Selenium** : Pour sites avec JavaScript
- **API REST** : Pour récupération de données via API
- **Base de données** : Export direct en BDD
- **Planification** : Scraping automatisé avec cron

## 🐛 Dépannage

### Problème : Aucune donnée extraite
```bash
python main.py --url "..." --schema schema.json --output test.csv --log-level DEBUG
```
Vérifiez les sélecteurs CSS dans les logs DEBUG.

### Problème : Timeout de connexion
```bash
python main.py --url "..." --timeout 30 --schema schema.json --output test.csv
```

### Problème : Encodage des caractères
Le script utilise UTF-8 par défaut. Pour les fichiers avec encodage différent, contactez le développeur.

## 📞 Support

Pour des adaptations spécifiques ou des questions techniques, référez-vous aux logs en mode DEBUG qui fournissent des informations détaillées sur le processus d'extraction.

## 📜 Licence

Script développé pour usage éducatif et professionnel. Respectez les conditions d'utilisation des sites web scraped.