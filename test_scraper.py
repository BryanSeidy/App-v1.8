#!/usr/bin/env python3
"""
Script de test pour démontrer l'utilisation du scraper web modulaire.
Inclut des exemples pratiques et des tests de validation.
"""

import json
import tempfile
from pathlib import Path

from scraper import WebScraper
from utils import setup_logging


def create_test_html():
    """
    Crée un fichier HTML de test pour les démonstrations.
    
    Returns:
        str: Chemin vers le fichier HTML de test
    """
    html_content = """
<!DOCTYPE html>
<html lang="fr">
<head>
    <meta charset="UTF-8">
    <title>Page de test pour scraping</title>
</head>
<body>
    <article>
        <h1 class="article-title">Premier Article de Test</h1>
        <div class="author-info">
            <span class="author-name">Jean Dupont</span>
            <time class="published">2024-01-15</time>
        </div>
        <div class="article-body">
            <p>Ceci est le premier paragraphe de l'article de test.</p>
            <p>Voici le deuxième paragraphe avec plus de contenu.</p>
            <p>Et enfin le troisième paragraphe pour compléter.</p>
        </div>
        <div class="tags">
            <a href="#" class="tag">python</a>
            <a href="#" class="tag">scraping</a>
            <a href="#" class="tag">web</a>
        </div>
    </article>
    
    <article>
        <h1 class="article-title">Deuxième Article de Test</h1>
        <div class="author-info">
            <span class="author-name">Marie Martin</span>
            <time class="published">2024-01-16</time>
        </div>
        <div class="article-body">
            <p>Contenu du deuxième article pour tester l'extraction multiple.</p>
            <p>Un autre paragraphe dans le deuxième article.</p>
        </div>
        <div class="tags">
            <a href="#" class="tag">automation</a>
            <a href="#" class="tag">data</a>
        </div>
    </article>
    
    <section class="news-list">
        <div class="news-item">
            <h2 class="news-title">Actualité 1</h2>
            <span class="news-date">2024-01-10</span>
            <p class="news-summary">Résumé de la première actualité.</p>
        </div>
        <div class="news-item">
            <h2 class="news-title">Actualité 2</h2>
            <span class="news-date">2024-01-11</span>
            <p class="news-summary">Résumé de la deuxième actualité.</p>
        </div>
        <div class="news-item">
            <h2 class="news-title">Actualité 3</h2>
            <span class="news-date">2024-01-12</span>
            <p class="news-summary">Résumé de la troisième actualité.</p>
        </div>
    </section>
</body>
</html>
    """
    
    # Création du fichier temporaire
    with tempfile.NamedTemporaryFile(mode='w', suffix='.html', delete=False, encoding='utf-8') as f:
        f.write(html_content)
        return f.name


def create_test_schemas():
    """
    Crée différents schémas de test.
    
    Returns:
        dict: Dictionnaire des schémas avec leurs noms
    """
    schemas = {
        "articles": {
            "title": "h1.article-title",
            "author": ".author-name",
            "date": "time.published",
            "content": ".article-body p",
            "tags": ".tags a.tag"
        },
        
        "news": {
            "title": "h2.news-title",
            "date": ".news-date",
            "summary": ".news-summary"
        },
        
        "mixed": {
            "titles": "h1, h2",
            "dates": "time, .news-date",
            "content": "p"
        }
    }
    
    schema_files = {}
    for name, schema in schemas.items():
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False, encoding='utf-8') as f:
            json.dump(schema, f, indent=2, ensure_ascii=False)
            schema_files[name] = f.name
    
    return schema_files


def test_basic_scraping():
    """
    Test de base du scraping avec fichier HTML local.
    """
    print("\n🧪 Test 1: Scraping de base avec fichier HTML")
    print("=" * 50)
    
    # Configuration du logging
    setup_logging("INFO")
    
    # Création des fichiers de test
    html_file = create_test_html()
    schema_files = create_test_schemas()
    
    try:
        # Initialisation du scraper
        scraper = WebScraper(downloads_dir="test_downloads")
        
        # Test avec le schéma "articles"
        print(f"📁 Fichier HTML: {html_file}")
        print(f"📋 Schéma: articles")
        
        results = scraper.scrape_from_file(html_file, schema_files["articles"])
        
        print(f"✅ Résultats extraits: {len(results)} éléments")
        for i, result in enumerate(results[:2]):  # Afficher les 2 premiers
            print(f"\n📄 Article {i+1}:")
            for field, value in result.items():
                if isinstance(value, list):
                    print(f"   {field}: {value[:2]}...")  # Première partie si liste
                else:
                    print(f"   {field}: {value}")
        
        # Export de test
        output_file = "test_results.json"
        scraper.export_data(results, output_file, "json")
        print(f"💾 Données exportées vers: {output_file}")
        
    except Exception as e:
        print(f"❌ Erreur lors du test: {e}")
    
    finally:
        # Nettoyage
        Path(html_file).unlink(missing_ok=True)
        for schema_file in schema_files.values():
            Path(schema_file).unlink(missing_ok=True)


def test_different_schemas():
    """
    Test de différents schémas sur le même contenu.
    """
    print("\n🧪 Test 2: Différents schémas sur le même contenu")
    print("=" * 50)
    
    # Configuration du logging
    setup_logging("WARNING")  # Moins verbeux pour ce test
    
    # Création des fichiers de test
    html_file = create_test_html()
    schema_files = create_test_schemas()
    
    try:
        scraper = WebScraper()
        
        for schema_name, schema_file in schema_files.items():
            print(f"\n📋 Test du schéma: {schema_name}")
            
            results = scraper.scrape_from_file(html_file, schema_file)
            print(f"   Éléments extraits: {len(results)}")
            
            if results:
                print(f"   Champs: {list(results[0].keys())}")
                # Aperçu du premier résultat
                first_result = results[0]
                for field, value in first_result.items():
                    if value:
                        display_value = str(value)[:50] + "..." if len(str(value)) > 50 else str(value)
                        print(f"   {field}: {display_value}")
    
    except Exception as e:
        print(f"❌ Erreur lors du test: {e}")
    
    finally:
        # Nettoyage
        Path(html_file).unlink(missing_ok=True)
        for schema_file in schema_files.values():
            Path(schema_file).unlink(missing_ok=True)


def test_error_handling():
    """
    Test de la gestion des erreurs.
    """
    print("\n🧪 Test 3: Gestion des erreurs")
    print("=" * 50)
    
    setup_logging("ERROR")  # Seulement les erreurs
    scraper = WebScraper()
    
    # Test 1: Fichier inexistant
    print("📋 Test fichier HTML inexistant...")
    try:
        scraper.scrape_from_file("fichier_inexistant.html", "schema_inexistant.json")
        print("❌ Erreur: devrait lever une exception")
    except FileNotFoundError:
        print("✅ Exception FileNotFoundError correctement levée")
    except Exception as e:
        print(f"❌ Exception inattendue: {e}")
    
    # Test 2: Schéma JSON invalide
    print("\n📋 Test schéma JSON invalide...")
    html_file = create_test_html()
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False, encoding='utf-8') as f:
        f.write("{ invalid json }")
        invalid_schema = f.name
    
    try:
        scraper.scrape_from_file(html_file, invalid_schema)
        print("❌ Erreur: devrait lever une exception JSON")
    except json.JSONDecodeError:
        print("✅ Exception JSONDecodeError correctement levée")
    except Exception as e:
        print(f"❌ Exception inattendue: {e}")
    
    # Test 3: URL inaccessible
    print("\n📋 Test URL inaccessible...")
    schema_files = create_test_schemas()
    try:
        scraper.scrape_from_url("http://url-inexistante-12345.com", schema_files["articles"])
        print("❌ Erreur: devrait lever une exception réseau")
    except Exception:
        print("✅ Exception réseau correctement levée")
    
    # Nettoyage
    Path(html_file).unlink(missing_ok=True)
    Path(invalid_schema).unlink(missing_ok=True)
    for schema_file in schema_files.values():
        Path(schema_file).unlink(missing_ok=True)


def demo_real_world_usage():
    """
    Démonstration d'usage réel avec un exemple concret.
    """
    print("\n🚀 Démonstration: Usage réel")
    print("=" * 50)
    
    # Création d'un schéma réaliste pour un site de news
    news_schema = {
        "headline": "h1, .headline, .title",
        "author": ".author, .byline, [rel='author']",
        "publish_date": "time, .date, .published",
        "article_text": ".content p, .article-body p, .entry-content p",
        "category": ".category, .section, .topic",
        "tags": ".tags a, .keywords a, .post-tags a"
    }
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False, encoding='utf-8') as f:
        json.dump(news_schema, f, indent=2, ensure_ascii=False)
        schema_file = f.name
    
    print("📋 Schéma créé pour sites de news génériques")
    print("🎯 Sélecteurs avec fallbacks multiples pour plus de robustesse")
    
    # Affichage du schéma
    print("\nContenu du schéma:")
    for field, selector in news_schema.items():
        print(f"   {field}: {selector}")
    
    print(f"\n💡 Usage suggéré:")
    print(f"   python main.py --url 'https://news-site.com/article' --schema {Path(schema_file).name} --output news.csv")
    
    # Nettoyage
    Path(schema_file).unlink(missing_ok=True)


if __name__ == "__main__":
    print("🕷️ Test du Script de Scraping Web Modulaire")
    print("=" * 50)
    
    try:
        # Exécution des tests
        test_basic_scraping()
        test_different_schemas()
        test_error_handling()
        demo_real_world_usage()
        
        print("\n🎉 Tous les tests sont terminés!")
        print("\n💡 Pour utiliser le scraper:")
        print("   python main.py --url 'URL' --schema schema.json --output data.csv")
        
    except KeyboardInterrupt:
        print("\n🛑 Tests interrompus par l'utilisateur")
    except Exception as e:
        print(f"\n❌ Erreur générale lors des tests: {e}")