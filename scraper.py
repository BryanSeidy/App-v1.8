"""
Module de scraping web avec support URL et fichier HTML local.
Utilise BeautifulSoup pour le parsing et requests pour les téléchargements.
"""

import json
import logging
import re
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Union
from urllib.parse import urlparse

import pandas as pd
import requests
from bs4 import BeautifulSoup

from utils import clean_text, create_directory, generate_filename, safe_filename


class WebScraper:
    """
    Classe principale pour le scraping web modulaire.
    """
    
    def __init__(self, downloads_dir: str = "downloads", timeout: int = 30, 
                 user_agent: str = None):
        """
        Initialise le scraper web.
        
        Args:
            downloads_dir (str): Dossier pour sauvegarder les pages téléchargées
            timeout (int): Timeout pour les requêtes HTTP
            user_agent (str): User-Agent pour les requêtes
        """
        self.downloads_dir = Path(downloads_dir)
        self.timeout = timeout
        self.logger = logging.getLogger(__name__)
        
        # Configuration de la session HTTP
        self.session = requests.Session()
        if user_agent:
            self.session.headers.update({'User-Agent': user_agent})
        
        # Création du dossier de téléchargement
        create_directory(self.downloads_dir)
    
    def download_page(self, url: str) -> Path:
        """
        Télécharge une page web et la sauvegarde localement.
        
        Args:
            url (str): URL de la page à télécharger
            
        Returns:
            Path: Chemin vers le fichier HTML sauvegardé
            
        Raises:
            requests.RequestException: Erreur lors du téléchargement
        """
        self.logger.info(f"Téléchargement de la page: {url}")
        
        try:
            # Requête HTTP
            response = self.session.get(url, timeout=self.timeout)
            response.raise_for_status()
            
            # Génération du nom de fichier
            parsed_url = urlparse(url)
            base_name = safe_filename(f"{parsed_url.netloc}_{parsed_url.path}")
            filename = generate_filename(base_name, "html")
            filepath = self.downloads_dir / filename
            
            # Sauvegarde du contenu
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(response.text)
            
            self.logger.info(f"Page sauvegardée: {filepath}")
            return filepath
            
        except requests.exceptions.Timeout:
            raise requests.RequestException(f"Timeout lors du téléchargement de {url}")
        except requests.exceptions.ConnectionError:
            raise requests.RequestException(f"Erreur de connexion pour {url}")
        except requests.exceptions.HTTPError as e:
            raise requests.RequestException(f"Erreur HTTP {e.response.status_code} pour {url}")
        except Exception as e:
            raise requests.RequestException(f"Erreur inattendue lors du téléchargement: {e}")
    
    def load_schema(self, schema_file: str) -> Dict:
        """
        Charge le schéma JSON d'extraction.
        
        Args:
            schema_file (str): Chemin vers le fichier JSON
            
        Returns:
            Dict: Schéma d'extraction
            
        Raises:
            FileNotFoundError: Fichier non trouvé
            json.JSONDecodeError: Erreur de parsing JSON
        """
        schema_path = Path(schema_file)
        
        if not schema_path.exists():
            raise FileNotFoundError(f"Fichier schema non trouvé: {schema_file}")
        
        try:
            with open(schema_path, 'r', encoding='utf-8') as f:
                schema = json.load(f)
            
            self.logger.info(f"Schéma chargé: {len(schema)} sélecteurs")
            return schema
            
        except json.JSONDecodeError as e:
            raise json.JSONDecodeError(f"Erreur de parsing du fichier JSON: {e}")
    
    def parse_html(self, html_content: str) -> BeautifulSoup:
        """
        Parse le contenu HTML avec BeautifulSoup.
        
        Args:
            html_content (str): Contenu HTML brut
            
        Returns:
            BeautifulSoup: Objet soup parsé
        """
        return BeautifulSoup(html_content, 'html.parser')
    
    def extract_data_with_selector(self, soup: BeautifulSoup, selector: str) -> List[str]:
        """
        Extrait les données avec un sélecteur CSS.
        
        Args:
            soup (BeautifulSoup): Objet soup
            selector (str): Sélecteur CSS
            
        Returns:
            List[str]: Liste des textes extraits
        """
        try:
            elements = soup.select(selector)
            
            if not elements:
                self.logger.warning(f"Aucun élément trouvé pour le sélecteur: {selector}")
                return []
            
            # Extraction du texte et nettoyage
            texts = []
            for element in elements:
                text = clean_text(element.get_text())
                if text:  # Ignorer les textes vides
                    texts.append(text)
            
            self.logger.debug(f"Sélecteur '{selector}': {len(texts)} éléments extraits")
            return texts
            
        except Exception as e:
            self.logger.error(f"Erreur lors de l'extraction avec '{selector}': {e}")
            return []
    
    def extract_all_data(self, soup: BeautifulSoup, schema: Dict) -> List[Dict]:
        """
        Extrait toutes les données selon le schéma fourni.
        
        Args:
            soup (BeautifulSoup): Objet soup
            schema (Dict): Schéma d'extraction
            
        Returns:
            List[Dict]: Liste des données extraites
        """
        self.logger.info("Extraction des données selon le schéma...")
        
        # Extraction des données pour chaque sélecteur
        extracted_data = {}
        max_length = 0
        
        for field_name, selector in schema.items():
            data = self.extract_data_with_selector(soup, selector)
            extracted_data[field_name] = data
            max_length = max(max_length, len(data))
        
        # Création d'une liste de dictionnaires (format structuré)
        results = []
        for i in range(max_length):
            row = {}
            for field_name in schema.keys():
                # Prendre la valeur à l'index i si elle existe, sinon None
                field_data = extracted_data[field_name]
                row[field_name] = field_data[i] if i < len(field_data) else None
            results.append(row)
        
        self.logger.info(f"Extraction terminée: {len(results)} enregistrements")
        return results
    
    def scrape_from_url(self, url: str, schema_file: str) -> List[Dict]:
        """
        Scrape une page web depuis une URL.
        
        Args:
            url (str): URL à scraper
            schema_file (str): Fichier de schéma JSON
            
        Returns:
            List[Dict]: Données extraites
        """
        # Téléchargement de la page
        html_file = self.download_page(url)
        
        # Scraping du fichier téléchargé
        return self.scrape_from_file(str(html_file), schema_file)
    
    def scrape_from_file(self, html_file: str, schema_file: str) -> List[Dict]:
        """
        Scrape un fichier HTML local.
        
        Args:
            html_file (str): Chemin vers le fichier HTML
            schema_file (str): Fichier de schéma JSON
            
        Returns:
            List[Dict]: Données extraites
        """
        # Vérification du fichier HTML
        html_path = Path(html_file)
        if not html_path.exists():
            raise FileNotFoundError(f"Fichier HTML non trouvé: {html_file}")
        
        # Chargement du schéma
        schema = self.load_schema(schema_file)
        
        # Lecture du fichier HTML
        self.logger.info(f"Lecture du fichier HTML: {html_file}")
        with open(html_path, 'r', encoding='utf-8') as f:
            html_content = f.read()
        
        # Parsing HTML
        soup = self.parse_html(html_content)
        
        # Extraction des données
        return self.extract_all_data(soup, schema)
    
    def export_data(self, data: List[Dict], output_file: str, format_type: str = "csv"):
        """
        Exporte les données dans le format spécifié.
        
        Args:
            data (List[Dict]): Données à exporter
            output_file (str): Fichier de sortie
            format_type (str): Format d'export (csv, json, excel)
        """
        if not data:
            self.logger.warning("Aucune donnée à exporter")
            return
        
        output_path = Path(output_file)
        
        # Création du DataFrame pandas
        df = pd.DataFrame(data)
        
        try:
            if format_type.lower() == "csv":
                df.to_csv(output_path, index=False, encoding='utf-8')
            elif format_type.lower() == "json":
                df.to_json(output_path, orient='records', indent=2, ensure_ascii=False)
            elif format_type.lower() == "excel":
                df.to_excel(output_path, index=False, engine='openpyxl')
            else:
                raise ValueError(f"Format non supporté: {format_type}")
            
            self.logger.info(f"Données exportées vers {output_path} (format: {format_type})")
            
        except Exception as e:
            self.logger.error(f"Erreur lors de l'export: {e}")
            raise