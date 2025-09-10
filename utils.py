"""
Module utilitaire pour le scraping web.
Contient les fonctions génériques de nettoyage, validation, export et logging.
"""

import logging
import re
import sys
from datetime import datetime
from pathlib import Path
from typing import Union


def setup_logging(level: str = "INFO", log_file: str = None):
    """
    Configure le système de logging.
    
    Args:
        level (str): Niveau de logging (DEBUG, INFO, WARNING, ERROR)
        log_file (str, optional): Fichier de log (si None, affichage console uniquement)
    """
    # Configuration du format de log
    log_format = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    date_format = "%Y-%m-%d %H:%M:%S"
    
    # Configuration du niveau
    numeric_level = getattr(logging, level.upper(), logging.INFO)
    
    # Configuration des handlers
    handlers = [logging.StreamHandler(sys.stdout)]
    
    if log_file:
        file_handler = logging.FileHandler(log_file, encoding='utf-8')
        handlers.append(file_handler)
    
    # Configuration globale
    logging.basicConfig(
        level=numeric_level,
        format=log_format,
        datefmt=date_format,
        handlers=handlers,
        force=True
    )
    
    # Réduction du niveau pour les bibliothèques externes
    logging.getLogger("urllib3").setLevel(logging.WARNING)
    logging.getLogger("requests").setLevel(logging.WARNING)


def clean_text(text: str) -> str:
    """
    Nettoie le texte extrait en supprimant les espaces inutiles,
    sauts de ligne et caractères spéciaux.
    
    Args:
        text (str): Texte brut à nettoyer
        
    Returns:
        str: Texte nettoyé
    """
    if not text:
        return ""
    
    # Suppression des balises HTML restantes
    text = re.sub(r'<[^>]+>', '', text)
    
    # Suppression des espaces multiples et des sauts de ligne
    text = re.sub(r'\s+', ' ', text)
    
    # Suppression des espaces en début/fin
    text = text.strip()
    
    # Suppression des caractères de contrôle
    text = re.sub(r'[\x00-\x1f\x7f-\x9f]', '', text)
    
    return text


def safe_filename(filename: str) -> str:
    """
    Convertit une chaîne en nom de fichier sûr.
    
    Args:
        filename (str): Nom de fichier potentiellement dangereux
        
    Returns:
        str: Nom de fichier sécurisé
    """
    # Remplacement des caractères interdits
    safe_name = re.sub(r'[<>:"/\\|?*]', '_', filename)
    
    # Suppression des points en début/fin
    safe_name = safe_name.strip('.')
    
    # Limitation de la longueur
    if len(safe_name) > 200:
        safe_name = safe_name[:200]
    
    # Fallback si le nom est vide
    if not safe_name:
        safe_name = "unnamed"
    
    return safe_name


def generate_filename(base_name: str, extension: str) -> str:
    """
    Génère un nom de fichier unique avec timestamp.
    
    Args:
        base_name (str): Nom de base
        extension (str): Extension (sans le point)
        
    Returns:
        str: Nom de fichier unique
    """
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    safe_base = safe_filename(base_name)
    return f"{safe_base}_{timestamp}.{extension}"


def create_directory(path: Union[str, Path]) -> Path:
    """
    Crée un dossier s'il n'existe pas.
    
    Args:
        path (Union[str, Path]): Chemin du dossier
        
    Returns:
        Path: Objet Path du dossier créé
    """
    dir_path = Path(path)
    dir_path.mkdir(parents=True, exist_ok=True)
    return dir_path


def validate_inputs(args):
    """
    Valide les paramètres d'entrée du script.
    
    Args:
        args: Arguments parsés par argparse
        
    Raises:
        FileNotFoundError: Si un fichier requis n'existe pas
        ValueError: Si un paramètre est invalide
    """
    logger = logging.getLogger(__name__)
    
    # Validation du fichier HTML (mode fichier)
    if args.file:
        html_path = Path(args.file)
        if not html_path.exists():
            raise FileNotFoundError(f"Fichier HTML non trouvé: {args.file}")
        if not html_path.suffix.lower() in ['.html', '.htm']:
            logger.warning(f"Extension inhabituelle pour le fichier HTML: {html_path.suffix}")
    
    # Validation du fichier de schéma
    schema_path = Path(args.schema)
    if not schema_path.exists():
        raise FileNotFoundError(f"Fichier de schéma non trouvé: {args.schema}")
    if not schema_path.suffix.lower() == '.json':
        raise ValueError(f"Le fichier de schéma doit être au format JSON")
    
    # Validation du timeout
    if args.timeout <= 0:
        raise ValueError(f"Le timeout doit être positif: {args.timeout}")
    
    # Validation du format de sortie
    valid_formats = ["csv", "json", "excel"]
    if args.format.lower() not in valid_formats:
        raise ValueError(f"Format non supporté: {args.format}. Formats valides: {valid_formats}")
    
    # Validation de l'extension du fichier de sortie
    output_path = Path(args.output)
    expected_extensions = {
        "csv": [".csv"],
        "json": [".json"],
        "excel": [".xlsx", ".xls"]
    }
    
    expected_exts = expected_extensions.get(args.format.lower(), [])
    if expected_exts and output_path.suffix.lower() not in expected_exts:
        logger.warning(f"Extension inhabituelle pour le format {args.format}: {output_path.suffix}")
    
    # Validation du dossier de sortie (création si nécessaire)
    output_dir = output_path.parent
    if output_dir != Path('.'):
        create_directory(output_dir)
    
    logger.info("✅ Validation des paramètres réussie")


def format_file_size(size_bytes: int) -> str:
    """
    Formate une taille en bytes de façon lisible.
    
    Args:
        size_bytes (int): Taille en bytes
        
    Returns:
        str: Taille formatée (ex: "1.2 MB")
    """
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size_bytes < 1024.0:
            return f"{size_bytes:.1f} {unit}"
        size_bytes /= 1024.0
    return f"{size_bytes:.1f} TB"


def print_summary(results: list, output_file: str, format_type: str):
    """
    Affiche un résumé des résultats.
    
    Args:
        results (list): Données extraites
        output_file (str): Fichier de sortie
        format_type (str): Format d'export
    """
    logger = logging.getLogger(__name__)
    
    if not results:
        logger.info("📝 Résumé: Aucune donnée extraite")
        return
    
    # Statistiques de base
    num_records = len(results)
    num_fields = len(results[0]) if results else 0
    
    # Taille du fichier de sortie
    output_path = Path(output_file)
    file_size = output_path.stat().st_size if output_path.exists() else 0
    
    logger.info("📝 Résumé de l'extraction:")
    logger.info(f"   • Enregistrements extraits: {num_records}")
    logger.info(f"   • Champs par enregistrement: {num_fields}")
    logger.info(f"   • Fichier de sortie: {output_file}")
    logger.info(f"   • Format: {format_type.upper()}")
    logger.info(f"   • Taille du fichier: {format_file_size(file_size)}")
    
    # Aperçu des champs
    if results:
        fields = list(results[0].keys())
        logger.info(f"   • Champs extraits: {', '.join(fields)}")


def handle_keyboard_interrupt():
    """
    Gère l'interruption clavier de façon propre.
    """
    logger = logging.getLogger(__name__)
    logger.info("🛑 Interruption détectée. Arrêt en cours...")
    sys.exit(0)