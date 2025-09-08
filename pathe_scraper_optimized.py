#!/usr/bin/env python3
"""
Script optimisé spécifiquement pour scraper Pathé Cinema
Avec contournement avancé des protections anti-bot
"""

import requests
from bs4 import BeautifulSoup
import pandas as pd
import re
import logging
import time
import random
from typing import List, Dict
import json

# Configuration
PATHE_URL = "https://www.pathe.ci/fr/cinemas/cinema-pathe-cap-sud"
OUTPUT_FILE = "films_pathe_optimized.csv"

# Configuration du logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


class PatheAntiBot:
    """Système avancé de contournement anti-bot"""
    
    @staticmethod
    def get_random_user_agent():
        """Retourne un User-Agent aléatoire réaliste"""
        user_agents = [
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:121.0) Gecko/20100101 Firefox/121.0',
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.2 Safari/605.1.15',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Edge/120.0.0.0 Safari/537.36'
        ]
        return random.choice(user_agents)
    
    @staticmethod
    def get_random_headers():
        """Génère des headers HTTP aléatoires mais réalistes"""
        base_headers = {
            'User-Agent': PatheAntiBot.get_random_user_agent(),
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8',
            'Accept-Language': random.choice([
                'fr-FR,fr;q=0.9,en-US;q=0.8,en;q=0.7',
                'en-US,en;q=0.9,fr;q=0.8',
                'fr-FR,fr;q=0.8,en-US;q=0.7,en;q=0.6'
            ]),
            'Accept-Encoding': 'gzip, deflate, br',
            'DNT': '1',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
            'Cache-Control': random.choice(['max-age=0', 'no-cache']),
            'Pragma': 'no-cache',
        }
        
        # Ajout aléatoire de headers supplémentaires
        optional_headers = {
            'Sec-Fetch-Dest': 'document',
            'Sec-Fetch-Mode': 'navigate',
            'Sec-Fetch-Site': random.choice(['none', 'same-origin', 'cross-site']),
            'Sec-Fetch-User': '?1',
            'Sec-CH-UA': '"Not_A Brand";v="8", "Chromium";v="120", "Google Chrome";v="120"',
            'Sec-CH-UA-Mobile': '?0',
            'Sec-CH-UA-Platform': f'"{random.choice(["Windows", "macOS", "Linux"])}"'
        }
        
        # Ajoute aléatoirement certains headers
        for key, value in optional_headers.items():
            if random.random() > 0.3:  # 70% de chance d'inclure
                base_headers[key] = value
        
        return base_headers


class PatheAdvancedScraper:
    """Scraper avancé avec multiples stratégies anti-détection"""
    
    def __init__(self, use_proxy_rotation=False):
        self.session = requests.Session()
        self.use_proxy_rotation = use_proxy_rotation
        self.failed_attempts = 0
        self.max_failed_attempts = 10
        
        # Liste de proxies publics (optionnel)
        self.proxy_list = [
            # Ajoutez ici vos proxies si nécessaire
            # {'http': 'http://proxy1:port', 'https': 'https://proxy1:port'},
        ]
        self.current_proxy_index = 0
        
        # Initialisation de la session
        self._setup_session()
    
    def _setup_session(self):
        """Configuration avancée de la session"""
        # Headers initiaux
        self.session.headers.update(PatheAntiBot.get_random_headers())
        
        # Configuration SSL et timeout
        self.session.verify = True
        
        # Désactive les warnings SSL si nécessaire
        import urllib3
        urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
    
    def _rotate_identity(self):
        """Change l'identité du scraper (headers, proxy si activé)"""
        logger.info("🔄 Rotation de l'identité...")
        
        # Nouveaux headers
        new_headers = PatheAntiBot.get_random_headers()
        self.session.headers.update(new_headers)
        logger.debug(f"Nouvel User-Agent: {new_headers['User-Agent'][:50]}...")
        
        # Rotation des proxies si activée
        if self.use_proxy_rotation and self.proxy_list:
            self.current_proxy_index = (self.current_proxy_index + 1) % len(self.proxy_list)
            current_proxy = self.proxy_list[self.current_proxy_index]
            self.session.proxies.update(current_proxy)
            logger.debug(f"Nouveau proxy: {current_proxy}")
        
        # Clear cookies pour éviter le tracking
        self.session.cookies.clear()
    
    def _human_delay(self, base_delay=3):
        """Simule un délai humain avec variation"""
        delay = random.uniform(base_delay, base_delay * 2.5)
        jitter = random.uniform(-0.5, 0.5)
        total_delay = max(1, delay + jitter)
        
        logger.debug(f"⏳ Délai humain: {total_delay:.2f}s")
        time.sleep(total_delay)
    
    def _make_request_with_retries(self, url: str, max_retries=5) -> requests.Response:
        """Effectue une requête avec retry intelligent"""
        
        for attempt in range(1, max_retries + 1):
            try:
                logger.info(f"🌐 Requête vers {url} (tentative {attempt}/{max_retries})")
                
                # Rotation d'identité après plusieurs échecs
                if attempt > 2:
                    self._rotate_identity()
                
                # Délai progressif
                if attempt > 1:
                    progressive_delay = 2 ** (attempt - 1)  # backoff exponentiel
                    self._human_delay(progressive_delay)
                else:
                    self._human_delay(2)
                
                # Requête
                response = self.session.get(
                    url,
                    timeout=20,
                    allow_redirects=True,
                    stream=False
                )
                
                logger.debug(f"📡 Status: {response.status_code}, Size: {len(response.content)} bytes")
                
                # Vérifications de succès
                if response.status_code == 200:
                    self.failed_attempts = 0
                    logger.info("✅ Requête réussie!")
                    return response
                    
                elif response.status_code == 403:
                    logger.warning(f"🚫 Erreur 403 détectée (tentative {attempt})")
                    self.failed_attempts += 1
                    
                    # Analyse du contenu pour identifier le type de blocage
                    if "cloudflare" in response.text.lower():
                        logger.warning("🛡️ Protection Cloudflare détectée")
                    elif "bot" in response.text.lower():
                        logger.warning("🤖 Détection de bot")
                    
                    if attempt < max_retries:
                        continue
                
                elif response.status_code in [429, 503]:
                    logger.warning(f"⏸️ Rate limiting détecté ({response.status_code})")
                    # Délai plus long pour rate limiting
                    self._human_delay(10)
                    if attempt < max_retries:
                        continue
                
                else:
                    response.raise_for_status()
                    
            except requests.exceptions.Timeout:
                logger.warning(f"⏰ Timeout (tentative {attempt})")
                if attempt < max_retries:
                    self._human_delay(5)
                    continue
                    
            except requests.exceptions.ConnectionError as e:
                logger.warning(f"🔌 Erreur de connexion: {e}")
                if attempt < max_retries:
                    self._human_delay(5)
                    continue
                    
            except Exception as e:
                logger.error(f"❌ Erreur inattendue: {e}")
                if attempt < max_retries:
                    self._human_delay(3)
                    continue
        
        # Si tous les essais ont échoué
        raise Exception(f"Impossible d'accéder à {url} après {max_retries} tentatives")
    
    def fetch_page(self, url: str) -> BeautifulSoup:
        """Récupère et parse une page avec gestion anti-bot"""
        
        # Vérification de sécurité
        if self.failed_attempts >= self.max_failed_attempts:
            raise Exception("Trop d'échecs consécutifs. Arrêt pour éviter le bannissement.")
        
        # Requête
        response = self._make_request_with_retries(url)
        
        # Vérifications du contenu
        if not response.text.strip():
            raise Exception("Page vide reçue")
        
        if len(response.text) < 1000:  # Page suspicieusement petite
            logger.warning("⚠️ Page inhabituellement petite reçue")
        
        # Parsing
        try:
            soup = BeautifulSoup(response.text, 'html.parser')
            logger.info(f"✅ Page parsée: {len(response.text)} caractères")
            
            # Vérification basique du contenu
            if not soup.find('title'):
                logger.warning("⚠️ Pas de balise title trouvée")
                
            return soup
            
        except Exception as e:
            logger.error(f"❌ Erreur de parsing: {e}")
            raise
    
    def find_movie_sections(self, soup: BeautifulSoup) -> List:
        """Trouve les sections films avec stratégies multiples"""
        movie_containers = []
        
        # Stratégie 1: Liens films spécifiques Pathé
        selectors = [
            'a[href*="/films-evenements/"]',
            'a[href*="/film/"]',
            '.movie-card',
            '.film-card',
            '[class*="movie"]',
            '[class*="film"]'
        ]
        
        for selector in selectors:
            elements = soup.select(selector)
            if elements:
                logger.info(f"🎬 {len(elements)} éléments trouvés avec '{selector}'")
                movie_containers.extend(elements)
        
        # Stratégie 2: Recherche par contenu texte
        if not movie_containers:
            logger.info("🔍 Recherche par patterns de texte...")
            all_links = soup.find_all('a', href=True)
            for link in all_links:
                href = link.get('href', '')
                text = link.get_text().strip()
                if ('film' in href.lower() or 'movie' in href.lower()) and len(text) > 2:
                    movie_containers.append(link)
        
        # Suppression des doublons
        unique_containers = []
        seen_hrefs = set()
        
        for container in movie_containers:
            href = container.get('href') if container.get('href') else str(container)
            if href not in seen_hrefs:
                seen_hrefs.add(href)
                unique_containers.append(container)
        
        logger.info(f"🎯 {len(unique_containers)} conteneurs uniques identifiés")
        return unique_containers
    
    def extract_movie_data(self, container) -> Dict[str, str]:
        """Extraction des données film optimisée"""
        movie_data = {
            'title': '',
            'genre': '',
            'duration': '',
            'audience': '',
            'showtimes': '',
            'url': ''
        }
        
        try:
            # URL du film
            if container.get('href'):
                movie_data['url'] = container.get('href')
            
            # Titre - stratégies multiples
            title = self.extract_title(container)
            movie_data['title'] = title
            
            # Informations depuis le texte
            full_text = container.get_text()
            movie_data['genre'] = self.extract_genre_from_text(full_text)
            movie_data['duration'] = self.extract_duration_from_text(full_text)
            movie_data['audience'] = self.extract_audience_from_text(full_text)
            movie_data['showtimes'] = self.extract_showtimes_from_text(full_text)
            
        except Exception as e:
            logger.warning(f"⚠️ Erreur extraction: {e}")
        
        return movie_data
    
    def extract_title(self, container) -> str:
        """Extraction du titre avec méthodes multiples"""
        # strategies = [
        #     lambda c: c.get_text().strip() if c.name == 'a' else None,
        #     lambda c: c.select_one('h1, h2, h3, h4, h5')?.get_text(strip=True),
        #     lambda c: c.select_one('[class*="title"]')?.get_text(strip=True),
        #     lambda c: c.select_one('span')?.get_text(strip=True),
        #     lambda c: c.get('title'),
        #     lambda c: c.get('alt')
        # ]
        
        for strategy in strategies:
            try:
                result = strategy(container)
                if result and len(result) > 1 and not re.match(r'^\d+:', result):
                    return self.clean_text(result)
            except:
                continue
        
        return ""
    
    def extract_genre_from_text(self, text: str) -> str:
        """Extraction du genre"""
        genres = [
            'Action', 'Aventure', 'Animation', 'Biographie', 'Comédie', 'Crime',
            'Documentaire', 'Drame', 'Famille', 'Fantasy', 'Histoire', 'Horreur',
            'Musique', 'Mystère', 'Romance', 'Science Fiction', 'Sport', 'Thriller',
            'Guerre', 'Western', 'Épouvante', 'Policier', 'Musical'
        ]
        
        found = []
        text_lower = text.lower()
        
        for genre in genres:
            if genre.lower() in text_lower:
                found.append(genre)
        
        return ", ".join(found)
    
    def extract_duration_from_text(self, text: str) -> str:
        """Extraction de la durée"""
        patterns = [
            r'(\d+h\d*min?)',
            r'(\d+h\d*)',
            r'(\d+ min)',
            r'\((\d+h\d*)\)'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return match.group(1)
        return ""
    
    def extract_audience_from_text(self, text: str) -> str:
        """Classification d'âge"""
        patterns = [
            r'Interdit aux moins de (\d+) ans',
            r'Tous publics?',
            r'\b(\d+\+)\b'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return match.group(0)
        return ""
    
    def extract_showtimes_from_text(self, text: str) -> str:
        """Horaires de projection"""
        times = re.findall(r'\b\d{1,2}:\d{2}\b', text)
        return ", ".join(set(times))  # Supprime les doublons
    
    def clean_text(self, text: str) -> str:
        """Nettoyage du texte"""
        if not text:
            return ""
        return re.sub(r'\s+', ' ', text.strip())
    
    def scrape_movies(self) -> List[Dict[str, str]]:
        """Scraping principal"""
        logger.info("🎬 Début du scraping Pathé Cinema")
        
        try:
            soup = self.fetch_page(PATHE_URL)
            containers = self.find_movie_sections(soup)
            
            if not containers:
                logger.warning("⚠️ Aucun conteneur de film trouvé")
                return []
            
            movies = []
            logger.info(f"🎯 Traitement de {len(containers)} conteneurs...")
            
            for i, container in enumerate(containers, 1):
                try:
                    movie_data = self.extract_movie_data(container)
                    
                    if movie_data['title']:
                        movies.append(movie_data)
                        logger.debug(f"✅ Film {i}: {movie_data['title']}")
                    else:
                        logger.debug(f"⏭️ Conteneur {i} ignoré (titre vide)")
                        
                    # Petite pause entre extractions
                    if i % 10 == 0:  # Pause tous les 10 films
                        self._human_delay(1)
                        
                except Exception as e:
                    logger.warning(f"⚠️ Erreur conteneur {i}: {e}")
            
            logger.info(f"🎉 Scraping terminé: {len(movies)} films extraits")
            return movies
            
        except Exception as e:
            logger.error(f"❌ Erreur critique du scraping: {e}")
            raise
    
    def export_to_csv(self, movies: List[Dict[str, str]], filename: str) -> bool:
        """Export CSV avec statistiques"""
        if not movies:
            logger.error("❌ Aucune donnée à exporter")
            return False
        
        try:
            df = pd.DataFrame(movies)
            df.to_csv(filename, index=False, encoding='utf-8-sig')  # utf-8-sig pour Excel
            logger.info(f"✅ Export réussi: {filename}")
            
            # Statistiques détaillées
            total = len(movies)
            stats = {
                'avec_genre': sum(1 for m in movies if m['genre']),
                'avec_duree': sum(1 for m in movies if m['duration']),
                'avec_horaires': sum(1 for m in movies if m['showtimes']),
                'avec_audience': sum(1 for m in movies if m['audience']),
                'avec_url': sum(1 for m in movies if m['url'])
            }
            
            print(f"\n📊 STATISTIQUES D'EXPORT:")
            print(f"{'='*40}")
            print(f"Total des films      : {total}")
            print(f"Avec genre          : {stats['avec_genre']:3d}/{total} ({stats['avec_genre']/total*100:.1f}%)")
            print(f"Avec durée          : {stats['avec_duree']:3d}/{total} ({stats['avec_duree']/total*100:.1f}%)")
            print(f"Avec horaires       : {stats['avec_horaires']:3d}/{total} ({stats['avec_horaires']/total*100:.1f}%)")
            print(f"Avec classification : {stats['avec_audience']:3d}/{total} ({stats['avec_audience']/total*100:.1f}%)")
            print(f"Avec URL            : {stats['avec_url']:3d}/{total} ({stats['avec_url']/total*100:.1f}%)")
            
            return True
            
        except Exception as e:
            logger.error(f"❌ Erreur export: {e}")
            return False


def main():
    """Fonction principale optimisée"""
    print("🎬 SCRAPER PATHÉ CINEMA - VERSION ANTI-BOT AVANCÉE")
    print("="*55)
    print("🛡️  Contournement intelligent des protections anti-bot")
    print("🔄 Rotation automatique des identités")
    print("⏱️  Délais humanisés adaptatifs")
    print("="*55)
    
    try:
        # Configuration du scraper
        scraper = PatheAdvancedScraper(use_proxy_rotation=False)  # Mettre True si vous avez des proxies
        
        print("\n🚀 Lancement du scraping...")
        
        # Scraping
        movies = scraper.scrape_movies()
        
        if not movies:
            print("❌ Aucun film trouvé. Vérifiez la structure du site.")
            return
        
        # Aperçu des résultats
        print(f"\n🎥 APERÇU DES RÉSULTATS ({min(3, len(movies))} premiers films):")
        print("-" * 50)
        
        for i, movie in enumerate(movies[:3], 1):
            print(f"\n{i}. 🎬 {movie['title'] or 'Titre non trouvé'}")
            if movie['genre']:
                print(f"   📁 Genre: {movie['genre']}")
            if movie['duration']:
                print(f"   ⏱️  Durée: {movie['duration']}")
            if movie['audience']:
                print(f"   👥 Public: {movie['audience']}")
            if movie['showtimes']:
                print(f"   🕐 Horaires: {movie['showtimes']}")
        
        # Export
        print(f"\n💾 Export en cours...")
        success = scraper.export_to_csv(movies, OUTPUT_FILE)
        
        if success:
            print(f"✅ Fichier généré avec succès: {OUTPUT_FILE}")
            print(f"📂 Vous pouvez maintenant ouvrir le fichier CSV")
        else:
            print("❌ Erreur lors de l'export")
        
    except KeyboardInterrupt:
        print("\n🛑 Arrêt demandé par l'utilisateur")
    except Exception as e:
        print(f"\n❌ ERREUR CRITIQUE: {e}")
        logger.exception("Détails de l'erreur:")
        
        # Suggestions de débogage
        print("\n🔧 SUGGESTIONS DE DÉBOGAGE:")
        print("1. Vérifiez votre connexion internet")
        print("2. Le site Pathé pourrait avoir changé de structure")
        print("3. Essayez avec des proxies (use_proxy_rotation=True)")
        print("4. Réduisez la fréquence des requêtes")


if __name__ == "__main__":
    main()