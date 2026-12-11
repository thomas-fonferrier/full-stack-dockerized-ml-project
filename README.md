lien dataset:
https://data.cityofnewyork.us/Environment/2018-Central-Park-Squirrel-Census-Squirrel-Data/vfnx-vebw/about_data

credits to the reddit user that suggested the dataset:
https://www.reddit.com/r/datasets/comments/g4e7f3/hilarious_datasets/

## Déploiement Render (sans Blueprint)

Créer **2 Web Services** Docker (pas Blueprint, pas Private Service).

### 1) MongoDB Atlas (gratuit)

1. Créer un cluster free sur https://cloud.mongodb.com
2. Network Access → Allow Access from Anywhere (`0.0.0.0/0`)
3. Database Access → user + password
4. Connect → Drivers → copier l’URI (`mongodb+srv://...`)

### 2) Web Service `mlops-server`

- New → **Web Service**
- Repo + branche `render`
- Language: **Docker**
- Root Directory: `server`
- Dockerfile Path: `./Dockerfile`
- Env vars:
  - `MONGO_URI` = ton URI Atlas

### 3) Web Service `mlops-client`

- New → **Web Service**
- Repo + branche `render`
- Language: **Docker**
- Root Directory: `client`
- Dockerfile Path: `./Dockerfile`
- Env vars:
  - `API_URL` = URL publique du server (`https://mlops-server-xxxx.onrender.com`)
