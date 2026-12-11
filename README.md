# Central Park Squirrel — ML full-stack

Application MLOps qui prédit si un écureuil de Central Park **fuit** (`runs_from`) à partir d’observations (localisation, période, âge, activités, signaux).

- **Client** : Streamlit (carte, formulaire, résultats illustrés)
- **Server** : FastAPI + RandomForest (`model.pkl`) + MongoDB
- **Infra locale** : Docker Compose (`mongo` + `server` + `client`)

## Dataset

lien dataset:  
https://data.cityofnewyork.us/Environment/2018-Central-Park-Squirrel-Census-Squirrel-Data/vfnx-vebw/about_data

credits to the reddit user that suggested the dataset:  
https://www.reddit.com/r/datasets/comments/g4e7f3/hilarious_datasets/

**Target** : `Runs from`  
**Features** : `X`, `Y`, `Shift`, `Date`, `Age`, `Primary Fur Color`, `Location`, activités et signaux comportementaux.

## Architecture

```text
Navigateur
    │
    ├─ http://localhost:8501  →  client (Streamlit)
    │                                │
    │                                │ API_URL=http://server:8000
    │                                ▼
    └─ http://localhost:8000  →  server (FastAPI + model.pkl)
                                     │
                                     │ hostname mongo:27017
                                     ▼
                                   mongo
```

| Dossier / service | Rôle                         | Port  |
|-------------------|------------------------------|-------|
| `client/`         | UI Streamlit                 | 8501  |
| `server/`         | API + prédiction + Mongo     | 8000  |
| `mongo`           | Base MongoDB                 | 27017 (interne) |
| `dataset/`        | CSV d’entraînement           | —     |

## Prérequis

- Docker + Docker Compose
- (optionnel) Python `>= 3.15` et [`uv`](https://github.com/astral-sh/uv) pour entraîner / lancer hors Docker

## Lancer avec Docker Compose

À la racine du repo :

```bash
docker compose up --build
```

Puis :

- UI : http://localhost:8501  
- API : http://localhost:8000/squirrels  

Arrêt :

```bash
docker compose down
```

Le client reçoit `API_URL=http://server:8000` via Compose.  
Le server se connecte à Mongo via le hostname Docker `mongo`.

## Entraîner le modèle (local)

```bash
cd server
uv sync
uv run src/server/train.py
# met à jour model.pkl
```

Pense à rebuild l’image server si tu changes `model.pkl` :

```bash
docker compose up --build server
```

## API

| Méthode | Route           | Description                         |
|---------|-----------------|-------------------------------------|
| `GET`   | `/squirrels`    | Liste des observations en base      |
| `POST`  | `/new_squirrel` | Prédit `runs_from` + insert MongoDB |

## Lancer hors Docker (dev)

### Server

```bash
cd server
uv sync
# Mongo doit tourner en local, ou via : docker run -d -p 27017:27017 mongo
uv run uvicorn server.app:app --host 0.0.0.0 --port 8000
```

### Client

```bash
cd client
uv sync
export API_URL="http://localhost:8000"
uv run streamlit run src/client/app.py --server.address 0.0.0.0 --server.port 8501
```
