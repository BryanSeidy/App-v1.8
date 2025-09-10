"""
Serveur FastAPI pour l'interface web du scraper modulaire.
Connecte l'interface HTML moderne avec les scripts de scraping Python.
"""

import asyncio
import json
import logging
import os
import tempfile
import uuid
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional

import uvicorn
from fastapi import FastAPI, HTTPException, UploadFile, File, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, HttpUrl

from scraper import WebScraper
from utils import setup_logging, validate_inputs
from config import PrebuiltSchemas, ScraperConfig


# Configuration de l'application
app = FastAPI(
    title="🕷️ Web Scraper Pro API",
    description="API REST pour le scraping web modulaire",
    version="1.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc"
)

# Configuration CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configuration du logging
setup_logging("INFO")
logger = logging.getLogger(__name__)

# Stockage des tâches en cours
active_tasks: Dict[str, Dict] = {}

# Modèles Pydantic pour l'API
class ScrapingRequest(BaseModel):
    """Modèle pour les requêtes de scraping."""
    source_type: str  # "url" ou "file"
    source_url: Optional[HttpUrl] = None
    schema_data: Dict[str, str]
    output_format: str = "csv"
    output_filename: str = "scraped_data"
    output_dir: str = "output"
    timeout: int = 30
    user_agent: str = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
    log_level: str = "INFO"
    downloads_dir: str = "downloads"

class ScrapingResponse(BaseModel):
    """Modèle pour les réponses de scraping."""
    task_id: str
    status: str
    message: str
    progress: int = 0
    results_count: int = 0
    output_file: Optional[str] = None
    error: Optional[str] = None

class SchemaValidationRequest(BaseModel):
    """Modèle pour la validation de schémas."""
    schema_data: Dict[str, str]

class CommandGenerationRequest(BaseModel):
    """Modèle pour la génération de commandes."""
    source_type: str
    source_url: Optional[str] = None
    source_file: Optional[str] = None
    schema_filename: str = "schema.json"
    output_format: str = "csv"
    output_filename: str = "scraped_data"
    timeout: int = 30
    log_level: str = "INFO"


# Routes de l'API

@app.get("/", response_class=HTMLResponse)
async def serve_interface():
    """Sert l'interface HTML principale."""
    try:
        # Lire le fichier HTML de l'interface
        interface_path = Path("interface.html")
        if interface_path.exists():
            with open(interface_path, "r", encoding="utf-8") as f:
                return f.read()
        else:
            return """
            <html>
                <body>
                    <h1>🕷️ Web Scraper Pro</h1>
                    <p>Interface non trouvée. Veuillez placer le fichier interface.html dans le dossier du serveur.</p>
                </body>
            </html>
            """
    except Exception as e:
        logger.error(f"Erreur lors du chargement de l'interface: {e}")
        raise HTTPException(status_code=500, detail="Erreur serveur")


@app.get("/api/schemas/prebuilt")
async def get_prebuilt_schemas():
    """Récupère la liste des schémas prédéfinis."""
    try:
        schemas = {}
        for schema_name in PrebuiltSchemas.list_available_schemas():
            if not schema_name.startswith('_'):
                schemas[schema_name.lower()] = PrebuiltSchemas.get_schema(schema_name)
        
        return {
            "schemas": schemas,
            "count": len(schemas)
        }
    except Exception as e:
        logger.error(f"Erreur lors de la récupération des schémas: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/schemas/validate")
async def validate_schema(request: SchemaValidationRequest):
    """Valide un schéma JSON."""
    try:
        schema_data = request.schema_data
        
        # Validation de base
        if not schema_data:
            raise HTTPException(status_code=400, detail="Le schéma ne peut pas être vide")
        
        # Vérification des sélecteurs CSS
        invalid_selectors = []
        for field, selector in schema_data.items():
            if not isinstance(selector, str) or not selector.strip():
                invalid_selectors.append(field)
        
        if invalid_selectors:
            return {
                "valid": False,
                "errors": [f"Sélecteur invalide pour: {', '.join(invalid_selectors)}"]
            }
        
        return {
            "valid": True,
            "message": f"Schéma valide avec {len(schema_data)} champs",
            "fields": list(schema_data.keys())
        }
        
    except Exception as e:
        logger.error(f"Erreur lors de la validation du schéma: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/command/generate")
async def generate_command(request: CommandGenerationRequest):
    """Génère la commande CLI équivalente."""
    try:
        command_parts = ["python", "main.py"]
        
        # Source
        if request.source_type == "url" and request.source_url:
            command_parts.extend(["--url", f'"{request.source_url}"'])
        elif request.source_type == "file" and request.source_file:
            command_parts.extend(["--file", f'"{request.source_file}"'])
        else:
            command_parts.extend(["--file", '"your-file.html"'])
        
        # Paramètres obligatoires
        command_parts.extend([
            "--schema", f'"{request.schema_filename}"',
            "--output", f'"{request.output_filename}.{request.output_format}"',
            "--format", request.output_format
        ])
        
        # Paramètres optionnels
        if request.timeout != 30:
            command_parts.extend(["--timeout", str(request.timeout)])
        
        if request.log_level != "INFO":
            command_parts.extend(["--log-level", request.log_level])
        
        command = " ".join(command_parts)
        
        return {
            "command": command,
            "parts": command_parts
        }
        
    except Exception as e:
        logger.error(f"Erreur lors de la génération de commande: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/scraping/start")
async def start_scraping(request: ScrapingRequest, background_tasks: BackgroundTasks):
    """Démarre une tâche de scraping en arrière-plan."""
    try:
        # Génération d'un ID unique pour la tâche
        task_id = str(uuid.uuid4())
        
        # Initialisation du statut de la tâche
        active_tasks[task_id] = {
            "status": "pending",
            "progress": 0,
            "message": "Initialisation...",
            "start_time": datetime.now(),
            "results_count": 0,
            "output_file": None,
            "error": None
        }
        
        # Lancement de la tâche en arrière-plan
        background_tasks.add_task(execute_scraping_task, task_id, request)
        
        return ScrapingResponse(
            task_id=task_id,
            status="pending",
            message="Tâche de scraping démarrée"
        )
        
    except Exception as e:
        logger.error(f"Erreur lors du démarrage du scraping: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/scraping/status/{task_id}")
async def get_scraping_status(task_id: str):
    """Récupère le statut d'une tâche de scraping."""
    try:
        if task_id not in active_tasks:
            raise HTTPException(status_code=404, detail="Tâche non trouvée")
        
        task_info = active_tasks[task_id]
        
        return ScrapingResponse(
            task_id=task_id,
            status=task_info["status"],
            message=task_info["message"],
            progress=task_info["progress"],
            results_count=task_info["results_count"],
            output_file=task_info["output_file"],
            error=task_info["error"]
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Erreur lors de la récupération du statut: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/scraping/results/{task_id}")
async def get_scraping_results(task_id: str, limit: int = 10):
    """Récupère un aperçu des résultats de scraping."""
    try:
        if task_id not in active_tasks:
            raise HTTPException(status_code=404, detail="Tâche non trouvée")
        
        task_info = active_tasks[task_id]
        
        if task_info["status"] != "completed":
            return {"message": "Scraping en cours ou échoué", "results": []}
        
        # Lecture du fichier de résultats
        output_file = task_info.get("output_file")
        if not output_file or not Path(output_file).exists():
            return {"message": "Fichier de résultats non trouvé", "results": []}
        
        # Chargement des résultats selon le format
        results = []
        try:
            if output_file.endswith('.json'):
                with open(output_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    results = data[:limit] if isinstance(data, list) else [data]
            
            elif output_file.endswith('.csv'):
                import pandas as pd
                df = pd.read_csv(output_file)
                results = df.head(limit).to_dict('records')
            
        except Exception as e:
            logger.warning(f"Erreur lors de la lecture des résultats: {e}")
        
        return {
            "task_id": task_id,
            "total_results": task_info["results_count"],
            "preview_count": len(results),
            "results": results
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Erreur lors de la récupération des résultats: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/download/{task_id}")
async def download_results(task_id: str):
    """Télécharge le fichier de résultats."""
    try:
        if task_id not in active_tasks:
            raise HTTPException(status_code=404, detail="Tâche non trouvée")
        
        task_info = active_tasks[task_id]
        output_file = task_info.get("output_file")
        
        if not output_file or not Path(output_file).exists():
            raise HTTPException(status_code=404, detail="Fichier non trouvé")
        
        return FileResponse(
            path=output_file,
            filename=Path(output_file).name,
            media_type='application/octet-stream'
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Erreur lors du téléchargement: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/upload/html")
async def upload_html_file(file: UploadFile = File(...)):
    """Upload d'un fichier HTML pour scraping."""
    try:
        # Vérification du type de fichier
        if not file.filename.lower().endswith(('.html', '.htm')):
            raise HTTPException(status_code=400, detail="Seuls les fichiers HTML sont acceptés")
        
        # Sauvegarde du fichier
        upload_dir = Path("uploads")
        upload_dir.mkdir(exist_ok=True)
        
        file_path = upload_dir / f"{uuid.uuid4()}_{file.filename}"
        
        with open(file_path, "wb") as f:
            content = await file.read()
            f.write(content)
        
        return {
            "filename": file.filename,
            "file_path": str(file_path),
            "size": len(content),
            "message": "Fichier uploadé avec succès"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Erreur lors de l'upload: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.delete("/api/scraping/cancel/{task_id}")
async def cancel_scraping(task_id: str):
    """Annule une tâche de scraping."""
    try:
        if task_id not in active_tasks:
            raise HTTPException(status_code=404, detail="Tâche non trouvée")
        
        active_tasks[task_id]["status"] = "cancelled"
        active_tasks[task_id]["message"] = "Tâche annulée par l'utilisateur"
        
        return {"message": "Tâche annulée avec succès"}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Erreur lors de l'annulation: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/health")
async def health_check():
    """Point de contrôle de santé de l'API."""
    return {
        "status": "healthy",
        "version": "1.0.0",
        "timestamp": datetime.now().isoformat(),
        "active_tasks": len(active_tasks)
    }


# Fonction de traitement des tâches
async def execute_scraping_task(task_id: str, request: ScrapingRequest):
    """
    Exécute une tâche de scraping en arrière-plan.
    """
    try:
        task_info = active_tasks[task_id]
        
        # Mise à jour du statut
        task_info["status"] = "running"
        task_info["message"] = "Initialisation du scraper..."
        task_info["progress"] = 10
        
        # Création du fichier de schéma temporaire
        schema_file = Path(f"temp_schema_{task_id}.json")
        with open(schema_file, 'w', encoding='utf-8') as f:
            json.dump(request.schema_data, f, indent=2, ensure_ascii=False)
        
        # Configuration du scraper
        scraper = WebScraper(
            downloads_dir=request.downloads_dir,
            timeout=request.timeout,
            user_agent=request.user_agent
        )
        
        task_info["progress"] = 30
        task_info["message"] = "Téléchargement de la page..."
        
        # Exécution du scraping
        results = []
        if request.source_type == "url" and request.source_url:
            results = scraper.scrape_from_url(str(request.source_url), str(schema_file))
        else:
            # Pour les fichiers uploadés, il faudrait gérer le chemin
            task_info["error"] = "Scraping de fichiers non encore implémenté"
            task_info["status"] = "failed"
            return
        
        task_info["progress"] = 70
        task_info["message"] = "Extraction des données..."
        
        # Export des résultats
        if results:
            # Création du dossier de sortie
            output_dir = Path(request.output_dir)
            output_dir.mkdir(exist_ok=True, parents=True)
            
            # Nom du fichier avec timestamp
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_filename = f"{request.output_filename}_{timestamp}.{request.output_format}"
            output_path = output_dir / output_filename
            
            scraper.export_data(results, str(output_path), request.output_format)
            
            task_info["output_file"] = str(output_path)
            task_info["results_count"] = len(results)
        
        task_info["progress"] = 100
        task_info["status"] = "completed"
        task_info["message"] = f"Scraping terminé avec succès! {len(results)} éléments extraits."
        
    except Exception as e:
        logger.error(f"Erreur dans la tâche {task_id}: {e}")
        task_info["status"] = "failed"
        task_info["error"] = str(e)
        task_info["message"] = f"Erreur: {str(e)}"
    
    finally:
        # Nettoyage du fichier de schéma temporaire
        if schema_file.exists():
            schema_file.unlink()


if __name__ == "__main__":
    # Configuration du serveur
    uvicorn.run(
        "app:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )