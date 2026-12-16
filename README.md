# Application de programmation distribuée

Cette application universitaire distribue deux traitements via Redis et RQ : le redimensionnement d'images et la vérification de nombres premiers. FastAPI reçoit les demandes, Redis conserve les tâches et un ou plusieurs workers les exécutent indépendamment.

## Architecture

Le navigateur appelle FastAPI. L'API valide la requête et place une fonction (`process_image` ou `process_primes`) dans la file `tasks`. Un worker RQ récupère la tâche, exécute le service métier et enregistre le résultat dans Redis. Pour les images, les fichiers doivent se trouver dans un volume partagé entre le backend et tous les workers (`uploads/` et `processed/`).

## Installation

Python 3.11 ou plus récent est recommandé.

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

Redis est fourni et configuré séparément. Ajustez `REDIS_URL` dans `.env` si nécessaire.

## Lancement

Dans un terminal, lancez l'API :

```powershell
uvicorn app.main:app --reload
```

Dans un ou plusieurs autres terminaux, lancez des workers :

```powershell
python run_worker.py
```

Ouvrez http://127.0.0.1:8000. Plusieurs processus `run_worker.py` consomment la même file et permettent de montrer le parallélisme. Redis doit être accessible avant l'envoi de tâches.

## API

- `POST /api/images` : upload multipart `file` (JPEG, PNG ou WebP).
- `POST /api/primes` : JSON `{"numbers": [2, 17, 21]}`.
- `GET /api/tasks/{task_id}` : statut et résultat.
- `GET /api/tasks` : dernières tâches.
- `GET /api/stats` : compteurs du tableau de bord.
- `GET /api/images/{filename}` : image traitée.
- `GET /api/health` : état de l'API et de Redis.

Les traitements ne sont jamais exécutés dans les endpoints : ceux-ci se limitent à valider et mettre en file les demandes. Les erreurs Redis renvoient HTTP 503 ; les formats et tailles d'image sont contrôlés avant écriture.

## Tests

Les tests des services et de validation API peuvent être lancés sans Redis :

```powershell
pytest -q
```

Les tests d'intégration RQ/Redis doivent être ajoutés ou lancés dans un environnement où Redis est réellement disponible. L'application ne simule pas Redis.
