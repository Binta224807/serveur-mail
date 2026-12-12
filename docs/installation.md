# Installation locale

## Prérequis

- **Docker Desktop** (Windows/macOS) ou **Docker Engine + plugin compose** (Linux).
- Sous Windows : Docker Desktop installe WSL2 automatiquement
  (`wsl --install` puis redémarrage si WSL2 n'est pas déjà présent).
- Ports libres : 25, 143, 465, 587, 993, 4190, 5173, 8000, 8080, 8180, 8443.

## Étapes

```bash
# 1. Config
cp .env.example .env
# éditer .env : secrets PostgreSQL, Django, Stalwart

# 2. Lancer la stack
docker compose up -d

# 3. Bootstrap de Stalwart (première fois uniquement)
#    Soumet l'objet Bootstrap via l'API JMAP puis redémarre le conteneur.
bash infrastructure/scripts/stalwart-init.sh

# 4. Migrations + super-admin de la plateforme
docker compose exec backend python manage.py migrate
docker compose exec backend python manage.py createsuperuser

# 5. Données de test (domaine example.test + alice/bob/admin)
docker compose exec backend python manage.py seed_test_data
```

## Accès

| Interface | URL |
|---|---|
| Application | http://localhost:8080 |
| API (docs OpenAPI) | http://localhost:8080/api/docs/ |
| Frontend Vite (direct) | http://localhost:5173 |
| Console Stalwart | https://localhost:8443/admin (cert auto-signé) |
| JMAP | http://localhost:8080/jmap (via Nginx) |

## Comptes de test

| Boîte | Mot de passe (seed) |
|---|---|
| alice@example.test | Test1234!local |
| bob@example.test | Test1234!local |
| admin@example.test | Test1234!local |

Le webmail se connecte avec ces identifiants (Basic auth JMAP), indépendamment
de la session de la plateforme.

## Commandes utiles

```bash
docker compose logs -f stalwart        # logs du moteur mail
docker compose exec backend pytest     # tests backend
docker compose exec frontend npm test  # tests frontend
cd frontend && npm run test:e2e        # tests E2E Playwright (stack démarrée requise)
docker compose down -v                 # reset complet (supprime les volumes)
```
