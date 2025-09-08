"""
Module de scraping pour données de films
Contient la classe MovieScraper pour extraire les données depuis Pathé et autres sites similaires
"""

import requests
from bs4 import BeautifulSoup
import logging
from typing import List, Dict, Optional
from pathlib import Path
import re
from utils import clean_text, parse_duration, parse_date


class MovieScraper:
    """Classe principale pour scraper les données de films"""
    
    def __init__(self, timeout: int = 10):
        """
        Initialise le scraper
        
        Args:
            timeout (int): Timeout pour les requêtes HTTP
        """
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
        logging.info("MovieScraper initialisé")
    
    def fetch_page(self, url: str) -> Optional[str]:
        """
        Télécharge le contenu HTML d'une page
        
        Args:
            url (str): URL de la page à télécharger
            
        Returns:
            Optional[str]: Contenu HTML ou None si erreur
        """
        try:
            logging.info(f"Téléchargement de la page: {url}")
            response = self.session.get(url, timeout=self.timeout)
            response.raise_for_status()
            
            logging.info(f"Page téléchargée avec succès ({len(response.content)} bytes)")
            return response.text
            
        except requests.exceptions.RequestException as e:
            logging.error(f"Erreur lors du téléchargement de {url}: {e}")
            return None
    
    def load_html_file(self, file_path: str) -> Optional[str]:
        """
        Charge un fichier HTML local
        
        Args:
            file_path (str): Chemin vers le fichier HTML
            
        Returns:
            Optional[str]: Contenu HTML ou None si erreur
        """
        try:
            path = Path(file_path)
            if not path.exists():
                logging.error(f"Fichier non trouvé: {file_path}")
                return None
            
            with open(path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            logging.info(f"Fichier HTML chargé: {file_path} ({len(content)} caractères)")
            return content
            
        except Exception as e:
            logging.error(f"Erreur lors du chargement de {file_path}: {e}")
            return None
    
    def parse_html(self, html_content: str) -> BeautifulSoup:
        """
        Parse le contenu HTML avec BeautifulSoup
        
        Args:
            html_content (str): Contenu HTML à parser
            
        Returns:
            BeautifulSoup: Objet BeautifulSoup parsé
        """
        try:
            soup = BeautifulSoup(html_content, 'html.parser')
            logging.info("HTML parsé avec succès")
            return soup
        except Exception as e:
            logging.error(f"Erreur lors du parsing HTML: {e}")
            raise
    
    def extract_movie_data(self, soup: BeautifulSoup, schema: Dict[str, str]) -> List[Dict[str, str]]:
        """
        Extrait les données des films selon le schéma fourni
        
        Args:
            soup (BeautifulSoup): Objet BeautifulSoup de la page
            schema (Dict[str, str]): Schéma des sélecteurs CSS
            
        Returns:
            List[Dict[str, str]]: Liste des films avec leurs données
        """
        movies = []
        
        try:
            # Tentative de détection automatique des conteneurs de films
            movie_containers = self.find_movie_containers(soup)
            
            if not movie_containers:
                logging.warning("Aucun conteneur de film trouvé")
                return movies
            
            logging.info(f"Nombre de conteneurs de films détectés: {len(movie_containers)}")
            
            for idx, container in enumerate(movie_containers):
                try:
                    movie_data = self.extract_single_movie(container, schema)
                    if movie_data and any(movie_data.values()):  # Vérifie qu'au moins un champ n'est pas vide
                        movies.append(movie_data)
                        logging.debug(f"Film {idx + 1} extrait: {movie_data.get('title', 'Titre inconnu')}")
                    else:
                        logging.debug(f"Film {idx + 1} ignoré (données insuffisantes)")
                        
                except Exception as e:
                    logging.warning(f"Erreur lors de l'extraction du film {idx + 1}: {e}")
                    continue
            
            logging.info(f"Nombre total de films extraits: {len(movies)}")
            return movies
            
        except Exception as e:
            logging.error(f"Erreur lors de l'extraction des données: {e}")
            return []
    
    def find_movie_containers(self, soup: BeautifulSoup) -> List:
        """
        Détecte automatiquement les conteneurs de films dans la page
        Adapté pour la structure typique de Pathé
        
        Args:
            soup (BeautifulSoup): Objet BeautifulSoup de la page
            
        Returns:
            List: Liste des conteneurs de films
        """
        # Sélecteurs possibles pour les conteneurs de films (à adapter selon le site)
        possible_selectors = [
            '.movie-item',
            '.film-item',
            '.movie-card',
            '.film-card',
            '.movie-listing-item',
            '.showtimes-movie',
            '[data-movie]',
            '.program-item',
            '.movie-block',
            'article[class*="movie"]',
            'div[class*="film"]',
            '.movie-info'
        ]
        
        for selector in possible_selectors:
            containers = soup.select(selector)
            if containers:
                logging.info(f"Conteneurs trouvés avec le sélecteur: {selector}")
                return containers
        
        # Si aucun sélecteur spécifique ne fonctionne, essayer une approche plus générique
        logging.warning("Aucun conteneur spécifique trouvé, utilisation de l'approche générique")
        return self.generic_container_detection(soup)
    
    def detect_by_content_patterns(self, soup: BeautifulSoup) -> List:
        """
        Détection basée sur les patterns de contenu typiques des films
        
        Args:
            soup (BeautifulSoup): Objet BeautifulSoup de la page
            
        Returns:
            List: Liste des conteneurs potentiels
        """
        containers = []
        
        # Recherche d'éléments contenant des mots-clés de films
        film_keywords = ['film', 'movie', 'séance', 'projection', 'horaire', 'min', 'h']
        
        # Cherche dans tous les divs et articles
        all_elements = soup.find_all(['div', 'article', 'section', 'li'])
        
        for element in all_elements:
            text_content = element.get_text().lower()
            
            # Vérifie si l'élément contient des indices de film
            keyword_count = sum(1 for keyword in film_keywords if keyword in text_content)
            
            if keyword_count >= 2:  # Au moins 2 mots-clés
                # Vérifie qu'il n'est pas trop grand (pas le body entier)
                if len(text_content) < 1000 and len(text_content) > 20:
                    containers.append(element)
        
        # Supprime les doublons et éléments parents/enfants
        unique_containers = self.remove_nested_containers(containers)
        
        logging.info(f"Détection par contenu: {len(unique_containers)} conteneurs trouvés")
        return unique_containers[:20]  # Limite à 20 pour éviter le spam
    
    def remove_nested_containers(self, containers: List) -> List:
        """
        Supprime les conteneurs imbriqués (parents/enfants)
        
        Args:
            containers (List): Liste des conteneurs
            
        Returns:
            List: Liste filtrée sans imbrications
        """
        filtered = []
        
        for container in containers:
            is_nested = False
            for other in containers:
                if container != other and container in other.find_all():
                    is_nested = True
                    break
            if not is_nested:
                filtered.append(container)
        
        return filtered
    
    def extract_single_movie(self, container, schema: Dict[str, str]) -> Dict[str, str]:
        """
        Extrait les données d'un seul film depuis son conteneur (optimisé pour Pathé)
        
        Args:
            container: Élément BeautifulSoup du conteneur du film
            schema (Dict[str, str]): Schéma des sélecteurs
            
        Returns:
            Dict[str, str]: Données du film
        """
        movie_data = {}
        
        for field, selector in schema.items():
            try:
                # Traitement spécial pour les champs Pathé
                if field == 'title':
                    movie_data[field] = self.extract_pathe_title(container)
                elif field == 'genre':
                    movie_data[field] = self.extract_pathe_genre(container)
                elif field == 'duration':
                    movie_data[field] = self.extract_pathe_duration(container)
                elif field == 'audience':
                    movie_data[field] = self.extract_pathe_audience(container)
                elif field == 'showtimes':
                    movie_data[field] = self.extract_pathe_showtimes(container)
                else:
                    # Extraction générique pour autres champs
                    element = container.select_one(selector)
                    if element:
                        raw_text = element.get_text(strip=True)
                        movie_data[field] = clean_text(raw_text)
                    else:
                        movie_data[field] = ""
                        
            except Exception as e:
                logging.warning(f"Erreur extraction champ '{field}': {e}")
                movie_data[field] = ""
        
        return movie_data
    
    def extract_pathe_title(self, container) -> str:
        """Extrait le titre spécifiquement pour Pathé"""
        # Plusieurs tentatives de sélecteurs pour le titre
        title_selectors = [
            'h3 span',  # D'après le HTML
            'span:first-child',
            '.tw-text-title-lg',
            'h3',
            'h2',
            'h1'
        ]
        
        for selector in title_selectors:
            element = container.select_one(selector)
            if element:
                title = clean_text(element.get_text())
                if title and len(title) > 2:  # Titre valide
                    return title
        
        return ""
    
    def extract_pathe_genre(self, container) -> str:
        """Extrait le genre spécifiquement pour Pathé"""
        # Cherche les spans avec du texte qui ressemble à des genres
        all_spans = container.find_all('span')
        genres = []
        
        for span in all_spans:
            text = span.get_text(strip=True)
            # Vérifie si c'est un genre (contient des mots-clés de genre)
            genre_keywords = ['Horror', 'Horreur', 'Science Fiction', 'Action', 'Drame', 
                            'Comédie', 'Thriller', 'Aventure', 'Fantasy', 'Romance',
                            'Epouvante', 'Documentaire', 'Animation']
            
            if any(keyword.lower() in text.lower() for keyword in genre_keywords):
                if text not in genres and len(text) > 2:
                    genres.append(text)
        
        return ", ".join(genres) if genres else ""
    
    def extract_pathe_duration(self, container) -> str:
        """Extrait la durée spécifiquement pour Pathé"""
        # Cherche les patterns de durée dans tous les textes
        all_text = container.get_text()
        
        # Patterns spécifiques observés: (1h42)
        duration_patterns = [
            r'\((\d+h\d*)\)',  # (1h42)
            r'\((\d+h \d+min?)\)',  # (1h 42min)
            r'(\d+h\d+min?)',  # 1h42min
            r'(\d+h\d*)',  # 1h42
        ]
        
        for pattern in duration_patterns:
            match = re.search(pattern, all_text)
            if match:
                return clean_text(match.group(1))
        
        return ""
    
    def extract_pathe_audience(self, container) -> str:
        """Extrait la classification d'âge spécifiquement pour Pathé"""
        all_text = container.get_text()
        
        # Patterns pour les classifications d'âge
        audience_patterns = [
            r'Interdit aux moins de (\d+) ans',
            r'Interdit aux? moins de (\d+) ans?',
            r'(\d+) ans et plus',
            r'Tous publics?'
        ]
        
        for pattern in audience_patterns:
            match = re.search(pattern, all_text, re.IGNORECASE)
            if match:
                if 'Tous publics' in match.group(0):
                    return "Tous publics"
                else:
                    return match.group(0)
        
        return ""
    
    def extract_pathe_showtimes(self, container) -> str:
        """Extrait les horaires spécifiquement pour Pathé"""
        # Cherche les patterns d'horaires: 12:15, 15:30, etc.
        time_pattern = r'\d{1,2}:\d{2}'
        all_text = container.get_text()
        
        times = re.findall(time_pattern, all_text)
        return ", ".join(times) if times else ""
    
    def scrape_from_url(self, url: str, schema: Dict[str, str]) -> List[Dict[str, str]]:
        """
        Scrape les données depuis une URL
        
        Args:
            url (str): URL à scraper
            schema (Dict[str, str]): Schéma des sélecteurs
            
        Returns:
            List[Dict[str, str]]: Liste des films extraits
        """
        html_content = self.fetch_page(url)
        if not html_content:
            return []
        
        soup = self.parse_html(html_content)
        return self.extract_movie_data(soup, schema)
    
    def scrape_from_file(self, file_path: str, schema: Dict[str, str]) -> List[Dict[str, str]]:
        """
        Scrape les données depuis un fichier HTML local
        
        Args:
            file_path (str): Chemin vers le fichier HTML
            schema (Dict[str, str]): Schéma des sélecteurs
            
        Returns:
            List[Dict[str, str]]: Liste des films extraits
        """
        html_content = self.load_html_file(file_path)
        if not html_content:
            return []
        
        soup = self.parse_html(html_content)
        return self.extract_movie_data(soup, schema)