#!/usr/bin/env python3
"""
Script de test rapide pour scraper Pathé Cap Sud
Usage: python quick_start.py
"""

import sys
import os
from scraper import MovieScraper
from utils import export_data, setup_logging
import json

# Configuration de base
PATHE_URL = "https://www.pathe.ci/fr/cinemas/cinema-pathe-cap-sud"
OUTPUT_FILE = "films_pathe.csv"

# Schéma optimisé spécifiquement pour Pathé (basé sur l'analyse réelle)
PATHE_SCHEMA = {
    "title": "h3 span, .tw-text-title-lg",
    "genre": "span.tw-text-regular-xs, .tw-text-regular-xs span",
    "duration": "span:contains('h'), span:contains('min')",
    "audience": "span:contains('Interdit'), span:contains('Tous publics')",
    "showtimes": ".tw-flex .tw-gap-1, time"
}

def main():
    """Test rapide du scraping Pathé"""
    print("🎬 Démarrage du scraping Pathé Cap Sud...")
    print(f"📡 URL: {PATHE_URL}")
    
    # Configuration logging
    setup_logging('INFO')
    
    # Initialisation du scraper
    scraper = MovieScraper(timeout=15)
    
    try:
        print("\n📥 Téléchargement de la page...")
        movies_data = scraper.scrape_from_url(PATHE_URL, PATHE_SCHEMA)
        
        if not movies_data:
            print("❌ Aucune donnée extraite. Vérifiez l'URL ou les sélecteurs.")
            return
        
        print(f"✅ {len(movies_data)} films trouvés !")
        
        # Affichage d'un échantillon
        if movies_data:
            print("\n📋 Aperçu des données extraites:")
            for i, movie in enumerate(movies_data[:3]):  # Affiche les 3 premiers
                print(f"\n🎥 Film {i+1}:")
                for key, value in movie.items():
                    if value:  # Affiche seulement les champs non vides
                        print(f"  {key}: {value}")
        
        # Export en CSV
        print(f"\n💾 Export en CSV: {OUTPUT_FILE}")
        success = export_data(movies_data, OUTPUT_FILE, 'csv')
        
        if success:
            print(f"✅ Export réussi ! Fichier: {OUTPUT_FILE}")
            
            # Statistiques
            non_empty_titles = sum(1 for movie in movies_data if movie.get('title'))
            print(f"📊 Statistiques: {non_empty_titles}/{len(movies_data)} films avec titre")
        else:
            print("❌ Échec de l'export")
            
    except Exception as e:
        print(f"❌ Erreur: {e}")
        return

if __name__ == "__main__":
    main()