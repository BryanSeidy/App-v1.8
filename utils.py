"""
Module utilitaire pour le scraping de films
Contient les fonctions de nettoyage, export et logging
"""

import logging
import pandas as pd
import json
import re
from typing import List, Dict, Any
from pathlib import Path
from datetime import datetime


def setup_logging(level: str = 'INFO'):
    """
    Configure le système de logging
    
    Args:
        level (str): Niveau de logging (DEBUG, INFO, WARNING, ERROR)
    """
    # Configuration du format de logging
    log_format = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    
    # Configuration du logger principal
    logging.basicConfig(
        level=getattr(logging, level.upper()),
        format=log_format,
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    # Supprime les logs trop verbeux des bibliothèques externes
    logging.getLogger('urllib3').setLevel(logging.WARNING)
    logging.getLogger('requests').setLevel(logging.WARNING)


def clean_text(text: str) -> str:
    """
    Nettoie le texte extrait (supprime espaces, sauts de ligne, caractères spéciaux)
    
    Args:
        text (str): Texte à nettoyer
        
    Returns:
        str: Texte nettoyé
    """
    if not text:
        return ""
    
    # Supprime les espaces en début/fin
    cleaned = text.strip()
    
    # Remplace les sauts de ligne multiples par un seul espace
    cleaned = re.sub(r'\n+', ' ', cleaned)
    
    # Remplace les espaces multiples par un seul espace
    cleaned = re.sub(r'\s+', ' ', cleaned)
    
    # Supprime les caractères de contrôle
    cleaned = re.sub(r'[\x00-\x1f\x7f-\x9f]', '', cleaned)
    
    # Supprime les caractères Unicode invisibles courants
    cleaned = re.sub(r'[\u200b\u200c\u200d\ufeff]', '', cleaned)
    
    return cleaned.strip()


def parse_duration(duration_text: str) -> str:
    """
    Parse et normalise la durée d'un film
    
    Args:
        duration_text (str): Texte contenant la durée
        
    Returns:
        str: Durée normalisée (format: "XXmin" ou "XhXXmin")
    """
    if not duration_text:
        return ""
    
    # Supprime tout sauf les chiffres, h et min
    cleaned = re.sub(r'[^0-9hmin\s]', '', duration_text.lower())
    
    # Cherche les patterns de durée
    patterns = [
        r'(\d+)h\s*(\d+)min',  # 2h 30min ou 2h30min
        r'(\d+)h\s*(\d+)',     # 2h 30 ou 2h30
        r'(\d+)h',             # 2h
        r'(\d+)min',           # 120min
        r'(\d+)'               # 120
    ]
    
    for pattern in patterns:
        match = re.search(pattern, cleaned)
        if match:
            groups = match.groups()
            if len(groups) == 2:  # Format avec heures et minutes
                hours = int(groups[0])
                minutes = int(groups[1])
                if hours > 0:
                    return f"{hours}h{minutes:02d}min"
                else:
                    return f"{minutes}min"
            elif len(groups) == 1:  # Format avec seulement heures ou minutes
                value = int(groups[0])
                if 'h' in cleaned:
                    return f"{value}h"
                elif value > 10:  # Probablement en minutes si > 10
                    return f"{value}min"
                else:
                    return f"{value}h"
    
    return duration_text  # Retourne le texte original si pas de match


def parse_date(date_text: str) -> str:
    """
    Parse et normalise les dates de projection
    
    Args:
        date_text (str): Texte contenant la date
        
    Returns:
        str: Date normalisée
    """
    if not date_text:
        return ""
    
    # Patterns de date courants
    date_patterns = [
        r'(\d{1,2})/(\d{1,2})/(\d{4})',      # DD/MM/YYYY
        r'(\d{1,2})-(\d{1,2})-(\d{4})',      # DD-MM-YYYY
        r'(\d{4})-(\d{1,2})-(\d{1,2})',      # YYYY-MM-DD
        r'(\d{1,2})\s+(janvier|février|mars|avril|mai|juin|juillet|août|septembre|octobre|novembre|décembre)\s+(\d{4})'  # DD mois YYYY
    ]
    
    # Mapping des mois français
    months_fr = {
        'janvier': '01', 'février': '02', 'mars': '03', 'avril': '04',
        'mai': '05', 'juin': '06', 'juillet': '07', 'août': '08',
        'septembre': '09', 'octobre': '10', 'novembre': '11', 'décembre': '12'
    }
    
    for pattern in date_patterns:
        match = re.search(pattern, date_text.lower())
        if match:
            groups = match.groups()
            if len(groups) == 3:
                if groups[1] in months_fr:  # Format avec mois en français
                    day = groups[0].zfill(2)
                    month = months_fr[groups[1]]
                    year = groups[2]
                    return f"{day}/{month}/{year}"
                else:
                    # Autres formats numériques
                    return "/".join([g.zfill(2) if len(g) < 3 else g for g in groups])
    
    return date_text  # Retourne le texte original si pas de match


def export_data(data: List[Dict[str, Any]], output_path: str, format_type: str = 'csv') -> bool:
    """
    Exporte les données dans le format demandé
    
    Args:
        data (List[Dict]): Données à exporter
        output_path (str): Chemin du fichier de sortie
        format_type (str): Format d'export ('csv', 'json', 'excel')
        
    Returns:
        bool: True si succès, False sinon
    """
    if not data:
        logging.error("Aucune donnée à exporter")
        return False
    
    try:
        output_file = Path(output_path)
        output_file.parent.mkdir(parents=True, exist_ok=True)
        
        if format_type.lower() == 'csv':
            return export_to_csv(data, output_file)
        elif format_type.lower() == 'json':
            return export_to_json(data, output_file)
        elif format_type.lower() == 'excel':
            return export_to_excel(data, output_file)
        else:
            logging.error(f"Format non supporté: {format_type}")
            return False
            
    except Exception as e:
        logging.error(f"Erreur lors de l'export: {e}")
        return False


def export_to_csv(data: List[Dict[str, Any]], output_file: Path) -> bool:
    """
    Exporte les données en CSV
    
    Args:
        data (List[Dict]): Données à exporter
        output_file (Path): Chemin du fichier CSV
        
    Returns:
        bool: True si succès
    """
    try:
        df = pd.DataFrame(data)
        df.to_csv(output_file, index=False, encoding='utf-8')
        logging.info(f"Export CSV réussi: {output_file}")
        return True
    except Exception as e:
        logging.error(f"Erreur export CSV: {e}")
        return False


def export_to_json(data: List[Dict[str, Any]], output_file: Path) -> bool:
    """
    Exporte les données en JSON
    
    Args:
        data (List[Dict]): Données à exporter
        output_file (Path): Chemin du fichier JSON
        
    Returns:
        bool: True si succès
    """
    try:
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        logging.info(f"Export JSON réussi: {output_file}")
        return True
    except Exception as e:
        logging.error(f"Erreur export JSON: {e}")
        return False


def export_to_excel(data: List[Dict[str, Any]], output_file: Path) -> bool:
    """
    Exporte les données en Excel
    
    Args:
        data (List[Dict]): Données à exporter
        output_file (Path): Chemin du fichier Excel
        
    Returns:
        bool: True si succès
    """
    try:
        df = pd.DataFrame(data)
        df.to_excel(output_file, index=False, engine='openpyxl')
        logging.info(f"Export Excel réussi: {output_file}")
        return True
    except Exception as e:
        logging.error(f"Erreur export Excel: {e}")
        return False


def validate_output_format(output_path: str, format_type: str) -> bool:
    """
    Valide la cohérence entre l'extension du fichier et le format demandé
    
    Args:
        output_path (str): Chemin du fichier de sortie
        format_type (str): Format demandé
        
    Returns:
        bool: True si cohérent
    """
    file_extension = Path(output_path).suffix.lower()
    format_extensions = {
        'csv': ['.csv'],
        'json': ['.json'],
        'excel': ['.xlsx', '.xls']
    }
    
    expected_extensions = format_extensions.get(format_type.lower(), [])
    if file_extension not in expected_extensions:
        logging.warning(f"Extension {file_extension} ne correspond pas au format {format_type}")
        return False
    
    return True


def get_file_stats(file_path: str) -> Dict[str, Any]:
    """
    Retourne les statistiques d'un fichier exporté
    
    Args:
        file_path (str): Chemin du fichier
        
    Returns:
        Dict: Statistiques du fichier
    """
    try:
        path = Path(file_path)
        if not path.exists():
            return {}
        
        stats = path.stat()
        return {
            'size_bytes': stats.st_size,
            'size_kb': round(stats.st_size / 1024, 2),
            'created': datetime.fromtimestamp(stats.st_ctime).isoformat(),
            'modified': datetime.fromtimestamp(stats.st_mtime).isoformat()
        }
    except Exception as e:
        logging.error(f"Erreur lors de la récupération des stats: {e}")
        return {}