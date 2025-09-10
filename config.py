"""
Configuration avancée pour le scraper web modulaire.
Permet de personnaliser le comportement sans modifier le code source.
"""

import os
from pathlib import Path


class ScraperConfig:
    """
    Configuration centralisée pour le scraper.
    """
    
    # Dossiers par défaut
    DEFAULT_DOWNLOADS_DIR = "downloads"
    DEFAULT_SCHEMAS_DIR = "schemas"
    DEFAULT_OUTPUT_DIR = "output"
    
    # Configuration HTTP
    DEFAULT_TIMEOUT = 30
    DEFAULT_MAX_RETRIES = 3
    DEFAULT_RETRY_DELAY = 1  # secondes
    
    # User-Agents prédéfinis
    USER_AGENTS = {
        "chrome": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
        "firefox": "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:89.0) Gecko/20100101 Firefox/89.0",
        "safari": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/14.1.1 Safari/605.1.15",
        "mobile": "Mozilla/5.0 (iPhone; CPU iPhone OS 14_6 like Mac OS X) AppleWebKit/605.1.15 (Mobile/15E148) Safari/604.1",
        "bot": "ScrapingBot/1.0 (+http://example.com/bot)"
    }
    
    # Headers HTTP personnalisés
    DEFAULT_HEADERS = {
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
        "Accept-Language": "fr-FR,fr;q=0.9,en;q=0.8",
        "Accept-Encoding": "gzip, deflate, br",
        "Connection": "keep-alive",
        "Upgrade-Insecure-Requests": "1",
    }
    
    # Configuration du nettoyage de texte
    TEXT_CLEANING = {
        "strip_whitespace": True,
        "remove_multiple_spaces": True,
        "remove_newlines": True,
        "remove_tabs": True,
        "remove_control_chars": True,
        "normalize_quotes": True,
        "remove_empty_results": True
    }
    
    # Configuration de l'export
    EXPORT_CONFIG = {
        "csv": {
            "encoding": "utf-8",
            "separator": ",",
            "quote_char": '"',
            "escape_char": "\\",
            "include_index": False
        },
        "json": {
            "ensure_ascii": False,
            "indent": 2,
            "orient": "records"
        },
        "excel": {
            "engine": "openpyxl",
            "include_index": False,
            "sheet_name": "Données"
        }
    }
    
    # Configuration du logging
    LOGGING_CONFIG = {
        "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        "date_format": "%Y-%m-%d %H:%M:%S",
        "file_encoding": "utf-8"
    }
    
    # Sélecteurs CSS communs (pour extension rapide des schémas)
    COMMON_SELECTORS = {
        "titles": [
            "h1", "h2.title", ".title", ".headline", ".post-title", 
            ".article-title", ".entry-title", "[data-title]"
        ],
        "authors": [
            ".author", ".by", ".byline", ".writer", ".post-author",
            "[rel='author']", ".author-name", "[data-author]"
        ],
        "dates": [
            "time", ".date", ".published", ".post-date", ".timestamp",
            "[datetime]", ".publication-date", "[data-date]"
        ],
        "content": [
            ".content p", ".article-body p", ".post-content p", 
            ".entry-content p", "article p", ".text p"
        ],
        "tags": [
            ".tags a", ".post-tags a", ".keywords a", ".categories a",
            ".tag", "[data-tag]"
        ],
        "images": [
            ".featured-image", ".post-image", ".article-image",
            "img[alt]", ".thumbnail", "[data-image]"
        ]
    }
    
    @classmethod
    def get_user_agent(cls, browser: str = "chrome") -> str:
        """
        Récupère un User-Agent prédéfini.
        
        Args:
            browser (str): Type de navigateur
            
        Returns:
            str: User-Agent string
        """
        return cls.USER_AGENTS.get(browser.lower(), cls.USER_AGENTS["chrome"])
    
    @classmethod
    def get_headers(cls, user_agent: str = None) -> dict:
        """
        Génère des headers HTTP avec User-Agent optionnel.
        
        Args:
            user_agent (str, optional): User-Agent personnalisé
            
        Returns:
            dict: Headers HTTP
        """
        headers = cls.DEFAULT_HEADERS.copy()
        if user_agent:
            headers["User-Agent"] = user_agent
        return headers
    
    @classmethod
    def create_schema_from_common(cls, fields: list) -> dict:
        """
        Crée un schéma à partir des sélecteurs communs.
        
        Args:
            fields (list): Liste des champs souhaités
            
        Returns:
            dict: Schéma généré
            
        Example:
            schema = ScraperConfig.create_schema_from_common(['titles', 'authors', 'dates'])
        """
        schema = {}
        for field in fields:
            if field in cls.COMMON_SELECTORS:
                selectors = cls.COMMON_SELECTORS[field]
                schema[field] = ", ".join(selectors)
            else:
                schema[field] = field  # Utiliser comme sélecteur direct
        return schema
    
    @classmethod
    def load_from_file(cls, config_file: str = "scraper_config.json"):
        """
        Charge la configuration depuis un fichier JSON.
        
        Args:
            config_file (str): Chemin vers le fichier de configuration
        """
        config_path = Path(config_file)
        if config_path.exists():
            import json
            try:
                with open(config_path, 'r', encoding='utf-8') as f:
                    config_data = json.load(f)
                
                # Mise à jour des attributs de classe
                for section, values in config_data.items():
                    if hasattr(cls, section.upper()):
                        current_config = getattr(cls, section.upper())
                        if isinstance(current_config, dict):
                            current_config.update(values)
                        else:
                            setattr(cls, section.upper(), values)
                            
            except (json.JSONDecodeError, Exception) as e:
                print(f"Erreur lors du chargement de la configuration: {e}")
    
    @classmethod
    def save_to_file(cls, config_file: str = "scraper_config.json"):
        """
        Sauvegarde la configuration actuelle dans un fichier JSON.
        
        Args:
            config_file (str): Chemin vers le fichier de configuration
        """
        config_data = {
            "user_agents": cls.USER_AGENTS,
            "default_headers": cls.DEFAULT_HEADERS,
            "text_cleaning": cls.TEXT_CLEANING,
            "export_config": cls.EXPORT_CONFIG,
            "logging_config": cls.LOGGING_CONFIG,
            "common_selectors": cls.COMMON_SELECTORS
        }
        
        import json
        try:
            with open(config_file, 'w', encoding='utf-8') as f:
                json.dump(config_data, f, indent=2, ensure_ascii=False)
            print(f"Configuration sauvegardée: {config_file}")
        except Exception as e:
            print(f"Erreur lors de la sauvegarde: {e}")


# Configuration des variables d'environnement
class EnvConfig:
    """
    Configuration basée sur les variables d'environnement.
    """
    
    @staticmethod
    def get_downloads_dir() -> str:
        return os.getenv("SCRAPER_DOWNLOADS_DIR", ScraperConfig.DEFAULT_DOWNLOADS_DIR)
    
    @staticmethod
    def get_timeout() -> int:
        return int(os.getenv("SCRAPER_TIMEOUT", ScraperConfig.DEFAULT_TIMEOUT))
    
    @staticmethod
    def get_user_agent() -> str:
        return os.getenv("SCRAPER_USER_AGENT", ScraperConfig.get_user_agent())
    
    @staticmethod
    def get_log_level() -> str:
        return os.getenv("SCRAPER_LOG_LEVEL", "INFO")
    
    @staticmethod
    def get_max_retries() -> int:
        return int(os.getenv("SCRAPER_MAX_RETRIES", ScraperConfig.DEFAULT_MAX_RETRIES))


# Schémas prédéfinis pour différents types de sites
class PrebuiltSchemas:
    """
    Collection de schémas prédéfinis pour les sites web populaires.
    """
    
    BLOG_ARTICLE = {
        "title": "h1, .post-title, .entry-title, .article-title",
        "author": ".author, .post-author, .byline, [rel='author']",
        "date": "time, .post-date, .published, .date",
        "content": ".post-content p, .entry-content p, .article-body p",
        "tags": ".tags a, .post-tags a, .categories a",
        "image": ".featured-image, .post-thumbnail img, .wp-post-image"
    }
    
    NEWS_ARTICLE = {
        "headline": "h1, .headline, .article-title",
        "subtitle": "h2, .subtitle, .article-subtitle",
        "author": ".author, .byline, .journalist",
        "publish_date": "time, .published, .date",
        "content": ".article-content p, .story-body p, .content p",
        "category": ".category, .section, .topic",
        "tags": ".tags a, .keywords a"
    }
    
    ECOMMERCE_PRODUCT = {
        "name": ".product-title, h1, .item-name",
        "price": ".price, .product-price, .cost",
        "description": ".product-description, .item-details",
        "rating": ".rating, .stars, .review-score",
        "availability": ".stock, .availability, .in-stock",
        "brand": ".brand, .manufacturer",
        "image": ".product-image img, .item-photo img"
    }
    
    JOB_LISTING = {
        "title": ".job-title, h1, .position-title",
        "company": ".company-name, .employer, .hiring-company",
        "location": ".job-location, .location, .workplace",
        "salary": ".salary, .compensation, .pay",
        "description": ".job-description p, .job-details p",
        "requirements": ".requirements li, .qualifications li",
        "posted_date": ".posted-date, time, .job-date"
    }
    
    REAL_ESTATE = {
        "title": ".property-title, h1, .listing-title",
        "price": ".price, .property-price, .listing-price",
        "address": ".address, .location, .property-address",
        "bedrooms": ".bedrooms, .beds, [data-bedrooms]",
        "bathrooms": ".bathrooms, .baths, [data-bathrooms]",
        "area": ".area, .size, .square-feet",
        "description": ".description p, .property-details p"
    }
    
    RECIPE = {
        "title": "h1, .recipe-title, .entry-title",
        "description": ".recipe-description, .recipe-summary",
        "prep_time": ".prep-time, .preparation-time, [data-prep-time]",
        "cook_time": ".cook-time, .cooking-time, [data-cook-time]",
        "servings": ".servings, .recipe-yield, [data-servings]",
        "ingredients": ".ingredients li, .recipe-ingredients li",
        "instructions": ".instructions li, .recipe-instructions li, .method li"
    }
    
    ACADEMIC_PAPER = {
        "title": "h1, .article-title, .paper-title",
        "authors": ".authors, .author-list, .paper-authors",
        "abstract": ".abstract, .paper-abstract",
        "keywords": ".keywords, .paper-keywords",
        "publication_date": ".publication-date, .pub-date, time",
        "journal": ".journal, .publication, .venue",
        "doi": ".doi, [data-doi]"
    }
    
    @classmethod
    def get_schema(cls, schema_type: str) -> dict:
        """
        Récupère un schéma prédéfini.
        
        Args:
            schema_type (str): Type de schéma
            
        Returns:
            dict: Schéma correspondant
        """
        return getattr(cls, schema_type.upper(), {})
    
    @classmethod
    def list_available_schemas(cls) -> list:
        """
        Liste tous les schémas disponibles.
        
        Returns:
            list: Noms des schémas disponibles
        """
        return [attr for attr in dir(cls) if not attr.startswith('_') and not callable(getattr(cls, attr))]
    
    @classmethod
    def save_schema_to_file(cls, schema_type: str, filename: str):
        """
        Sauvegarde un schéma prédéfini dans un fichier JSON.
        
        Args:
            schema_type (str): Type de schéma
            filename (str): Nom du fichier de sortie
        """
        import json
        
        schema = cls.get_schema(schema_type)
        if schema:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(schema, f, indent=2, ensure_ascii=False)
            print(f"Schéma {schema_type} sauvegardé: {filename}")
        else:
            print(f"Schéma {schema_type} non trouvé")


# Utilitaires de configuration
class ConfigUtils:
    """
    Utilitaires pour la gestion de configuration.
    """
    
    @staticmethod
    def create_project_structure(base_dir: str = "."):
        """
        Crée la structure de dossiers recommandée pour le projet.
        
        Args:
            base_dir (str): Dossier de base du projet
        """
        base_path = Path(base_dir)
        
        # Création des dossiers
        directories = [
            "downloads",
            "schemas",
            "output",
            "logs",
            "config"
        ]
        
        for directory in directories:
            dir_path = base_path / directory
            dir_path.mkdir(parents=True, exist_ok=True)
            
            # Création d'un fichier .gitkeep pour les dossiers vides
            gitkeep_file = dir_path / ".gitkeep"
            if not any(dir_path.iterdir()):  # Si le dossier est vide
                gitkeep_file.touch()
        
        print(f"Structure de projet créée dans: {base_path.absolute()}")
    
    @staticmethod
    def generate_example_schemas(output_dir: str = "schemas"):
        """
        Génère des exemples de schémas dans le dossier spécifié.
        
        Args:
            output_dir (str): Dossier de sortie pour les schémas
        """
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        # Génération de tous les schémas prédéfinis
        for schema_name in PrebuiltSchemas.list_available_schemas():
            if not schema_name.startswith('_') and not callable(getattr(PrebuiltSchemas, schema_name)):
                filename = f"{schema_name.lower()}_schema.json"
                PrebuiltSchemas.save_schema_to_file(schema_name, output_path / filename)
        
        print(f"Schémas d'exemple générés dans: {output_path.absolute()}")
    
    @staticmethod
    def create_env_file(filename: str = ".env"):
        """
        Crée un fichier .env avec les variables d'environnement par défaut.
        
        Args:
            filename (str): Nom du fichier .env
        """
        env_content = """# Configuration du scraper web modulaire

# Dossiers
SCRAPER_DOWNLOADS_DIR=downloads
SCRAPER_OUTPUT_DIR=output
SCRAPER_SCHEMAS_DIR=schemas

# Configuration HTTP
SCRAPER_TIMEOUT=30
SCRAPER_MAX_RETRIES=3
SCRAPER_USER_AGENT=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36

# Logging
SCRAPER_LOG_LEVEL=INFO
SCRAPER_LOG_FILE=logs/scraper.log

# Options avancées
SCRAPER_DELAY_BETWEEN_REQUESTS=1
SCRAPER_RESPECT_ROBOTS_TXT=true
SCRAPER_MAX_CONCURRENT_REQUESTS=5
"""
        
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(env_content)
        
        print(f"Fichier d'environnement créé: {filename}")
    
    @staticmethod
    def validate_schema(schema_file: str) -> bool:
        """
        Valide un fichier de schéma JSON.
        
        Args:
            schema_file (str): Chemin vers le fichier de schéma
            
        Returns:
            bool: True si le schéma est valide
        """
        import json
        
        try:
            with open(schema_file, 'r', encoding='utf-8') as f:
                schema = json.load(f)
            
            # Vérifications de base
            if not isinstance(schema, dict):
                print("❌ Le schéma doit être un objet JSON")
                return False
            
            if not schema:
                print("❌ Le schéma ne peut pas être vide")
                return False
            
            # Vérification des sélecteurs
            for field, selector in schema.items():
                if not isinstance(selector, str):
                    print(f"❌ Le sélecteur pour '{field}' doit être une chaîne")
                    return False
                
                if not selector.strip():
                    print(f"❌ Le sélecteur pour '{field}' ne peut pas être vide")
                    return False
            
            print(f"✅ Schéma valide: {len(schema)} champs")
            return True
            
        except json.JSONDecodeError as e:
            print(f"❌ Erreur JSON: {e}")
            return False
        except FileNotFoundError:
            print(f"❌ Fichier non trouvé: {schema_file}")
            return False
        except Exception as e:
            print(f"❌ Erreur inattendue: {e}")
            return False


if __name__ == "__main__":
    """
    Script utilitaire pour la configuration du scraper.
    """
    import sys
    
    if len(sys.argv) < 2:
        print("Usage:")
        print("  python config.py init              # Crée la structure du projet")
        print("  python config.py schemas           # Génère les schémas d'exemple")
        print("  python config.py env               # Crée le fichier .env")
        print("  python config.py validate SCHEMA  # Valide un fichier de schéma")
        print("  python config.py list-schemas     # Liste les schémas prédéfinis")
        sys.exit(1)
    
    command = sys.argv[1].lower()
    
    if command == "init":
        ConfigUtils.create_project_structure()
        ConfigUtils.create_env_file()
        print("🎉 Projet initialisé avec succès!")
        
    elif command == "schemas":
        ConfigUtils.generate_example_schemas()
        
    elif command == "env":
        ConfigUtils.create_env_file()
        
    elif command == "validate":
        if len(sys.argv) < 3:
            print("❌ Veuillez spécifier le fichier de schéma à valider")
            sys.exit(1)
        ConfigUtils.validate_schema(sys.argv[2])
        
    elif command == "list-schemas":
        schemas = PrebuiltSchemas.list_available_schemas()
        print("📋 Schémas prédéfinis disponibles:")
        for schema in schemas:
            if not schema.startswith('_'):
                print(f"  • {schema.lower()}")
        
    else:
        print(f"❌ Commande inconnue: {command}")
        sys.exit(1)