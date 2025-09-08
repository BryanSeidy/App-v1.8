#!/usr/bin/env python3
"""
Script principal pour scraper des données de films depuis le site Pathé
Auteur: Assistant IA
Version: 1.0
"""

import argparse
import json
import sys
from pathlib import Path
from scraper import MovieScraper
from utils import setup_logging, export_data
import logging


def parse_arguments():
    """Parse les arguments de ligne de commande"""
    parser = argparse.ArgumentParser(
        description="Script de scraping pour données de films - Pathé Cinema",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Exemples d'utilisation:
  python main.py --url "https://www.pathe.ci/fr/cinemas/cinema-pathe-cap-sud" --schema schema_films.json --output films.csv
  python main.py --file "pathe_page.html" --schema schema_films.json --output films.json
  python main.py --url "https://www.pathe.ci/fr/cinemas/cinema-pathe-cap-sud" --schema schema_films.json --output films.xlsx --format excel
        """
    )
    
    # Groupe mutuellement exclusif pour URL ou fichier
    source_group = parser.add_mutually_exclusive_group(required=True)
    source_group.add_argument(
        '--url', 
        type=str, 
        help='URL de la page à scraper'
    )
    source_group.add_argument(
        '--file', 
        type=str, 
        help='Chemin vers le fichier HTML local'
    )
    
    parser.add_argument(
        '--schema', 
        type=str, 
        required=True,
        help='Chemin vers le fichier JSON contenant les sélecteurs CSS'
    )
    
    parser.add_argument(
        '--output', 
        type=str, 
        required=True,
        help='Nom du fichier de sortie'
    )
    
    parser.add_argument(
        '--format', 
        type=str, 
        choices=['csv', 'json', 'excel'],
        default='csv',
        help='Format de sortie (défaut: csv)'
    )
    
    parser.add_argument(
        '--log-level', 
        type=str, 
        choices=['DEBUG', 'INFO', 'WARNING', 'ERROR'],
        default='INFO',
        help='Niveau de logging (défaut: INFO)'
    )
    
    parser.add_argument(
        '--timeout', 
        type=int, 
        default=10,
        help='Timeout pour les requêtes HTTP en secondes (défaut: 10)'
    )
    
    return parser.parse_args()


def load_schema(schema_path):
    """Charge le schéma JSON des sélecteurs"""
    try:
        with open(schema_path, 'r', encoding='utf-8') as f:
            schema = json.load(f)
        logging.info(f"Schéma chargé depuis: {schema_path}")
        return schema
    except FileNotFoundError:
        logging.error(f"Fichier schéma non trouvé: {schema_path}")
        sys.exit(1)
    except json.JSONDecodeError as e:
        logging.error(f"Erreur de parsing JSON dans le schéma: {e}")
        sys.exit(1)


def validate_schema(schema):
    """Valide la structure du schéma"""
    required_fields = ['title', 'genre', 'duration', 'date', 'audience']
    
    if not isinstance(schema, dict):
        logging.error("Le schéma doit être un dictionnaire")
        return False
    
    missing_fields = [field for field in required_fields if field not in schema]
    if missing_fields:
        logging.warning(f"Champs manquants dans le schéma: {missing_fields}")
    
    return True


def main():
    """Fonction principale"""
    args = parse_arguments()
    
    # Configuration du logging
    setup_logging(args.log_level)
    
    # Chargement et validation du schéma
    schema = load_schema(args.schema)
    if not validate_schema(schema):
        sys.exit(1)
    
    # Initialisation du scraper
    scraper = MovieScraper(timeout=args.timeout)
    
    try:
        # Extraction des données
        if args.url:
            logging.info(f"Début du scraping depuis l'URL: {args.url}")
            movies_data = scraper.scrape_from_url(args.url, schema)
        else:
            logging.info(f"Début du scraping depuis le fichier: {args.file}")
            movies_data = scraper.scrape_from_file(args.file, schema)
        
        if not movies_data:
            logging.warning("Aucune donnée extraite")
            return
        
        logging.info(f"Nombre de films extraits: {len(movies_data)}")
        
        # Export des données
        success = export_data(movies_data, args.output, args.format)
        
        if success:
            logging.info(f"Données exportées avec succès dans: {args.output}")
            print(f"✅ Scraping terminé ! {len(movies_data)} films extraits.")
            print(f"📄 Données sauvegardées dans: {args.output}")
        else:
            logging.error("Échec de l'export des données")
            sys.exit(1)
            
    except KeyboardInterrupt:
        logging.info("Arrêt demandé par l'utilisateur")
        sys.exit(0)
    except Exception as e:
        logging.error(f"Erreur inattendue: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()