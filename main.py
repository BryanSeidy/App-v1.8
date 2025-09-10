#!/usr/bin/env python3
"""
Script principal de scraping web modulaire
Permet d'extraire des données depuis une URL ou un fichier HTML local
selon un schéma JSON défini par l'utilisateur.

Usage:
    python main.py --url "https://example.com" --schema schema.json --output data.csv
    python main.py --file "page.html" --schema schema.json --output data.json
"""

import argparse
import logging
import sys
from pathlib import Path

from scraper import WebScraper
from utils import setup_logging, validate_inputs


def parse_arguments():
    """
    Parse les arguments de ligne de commande.
    
    Returns:
        argparse.Namespace: Arguments parsés
    """
    parser = argparse.ArgumentParser(
        description="Script de scraping web modulaire",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Exemples:
  python main.py --url "https://example.com/article" --schema schema.json --output data.csv
  python main.py --file "page.html" --schema schema.json --output data.json --format excel
        """
    )
    
    # Groupe pour source de données (mutuellement exclusif)
    source_group = parser.add_mutually_exclusive_group(required=True)
    source_group.add_argument(
        "--url", 
        type=str, 
        help="URL de la page web à scraper"
    )
    source_group.add_argument(
        "--file", 
        type=str, 
        help="Chemin vers le fichier HTML local"
    )
    
    # Arguments obligatoires
    parser.add_argument(
        "--schema", 
        type=str, 
        required=True,
        help="Chemin vers le fichier JSON contenant le schéma d'extraction"
    )
    parser.add_argument(
        "--output", 
        type=str, 
        required=True,
        help="Nom du fichier de sortie"
    )
    
    # Arguments optionnels
    parser.add_argument(
        "--format", 
        type=str, 
        choices=["csv", "json", "excel"], 
        default="csv",
        help="Format de sortie (défaut: csv)"
    )
    parser.add_argument(
        "--downloads-dir", 
        type=str, 
        default="downloads",
        help="Dossier pour sauvegarder les pages téléchargées (défaut: downloads)"
    )
    parser.add_argument(
        "--log-level", 
        type=str, 
        choices=["DEBUG", "INFO", "WARNING", "ERROR"], 
        default="INFO",
        help="Niveau de logging (défaut: INFO)"
    )
    parser.add_argument(
        "--timeout", 
        type=int, 
        default=30,
        help="Timeout pour les requêtes HTTP en secondes (défaut: 30)"
    )
    parser.add_argument(
        "--user-agent", 
        type=str,
        default="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        help="User-Agent pour les requêtes HTTP"
    )
    
    return parser.parse_args()


def main():
    """
    Fonction principale du script.
    """
    # Parse des arguments
    args = parse_arguments()
    
    # Configuration du logging
    setup_logging(args.log_level)
    logger = logging.getLogger(__name__)
    
    try:
        # Validation des entrées
        logger.info("Validation des paramètres d'entrée...")
        validate_inputs(args)
        
        # Initialisation du scraper
        logger.info("Initialisation du scraper...")
        scraper = WebScraper(
            downloads_dir=args.downloads_dir,
            timeout=args.timeout,
            user_agent=args.user_agent
        )
        
        # Exécution du scraping selon le mode
        if args.url:
            logger.info(f"Mode URL: Scraping de {args.url}")
            results = scraper.scrape_from_url(
                url=args.url,
                schema_file=args.schema
            )
        else:
            logger.info(f"Mode fichier: Scraping de {args.file}")
            results = scraper.scrape_from_file(
                html_file=args.file,
                schema_file=args.schema
            )
        
        # Export des résultats
        if results:
            logger.info(f"Export des données vers {args.output}")
            scraper.export_data(results, args.output, args.format)
            logger.info(f"✅ Scraping terminé avec succès! Données exportées vers {args.output}")
            logger.info(f"📊 {len(results)} éléments extraits")
        else:
            logger.warning("⚠️ Aucune donnée extraite")
            
    except KeyboardInterrupt:
        logger.info("🛑 Arrêt demandé par l'utilisateur")
        sys.exit(1)
    except Exception as e:
        logger.error(f"❌ Erreur lors de l'exécution: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()