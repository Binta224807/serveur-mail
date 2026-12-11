# Mail Platform

Plateforme complète d'hébergement de messagerie électronique :

- **Moteur de messagerie** : [Stalwart Mail Server](https://stalw.art) (SMTP, IMAP, JMAP)
- **Backend d'administration** : Django + DRF + PostgreSQL + Celery/Redis
- **Frontend** : Vue 3 + TypeScript + Vite + Tailwind + Pinia + TanStack Query
- **Orchestration** : Docker Compose + Nginx

## Prérequis

- Docker Desktop (avec WSL2 sous Windows) + Docker Compose v2
- Git

## Démarrage local

```bash
cp .env.example .env        # adapter les secrets
docker compose up -d        # lance les 8 services
./infrastructure/scripts/stalwart-init.sh   # bootstrap de Stalwart (1re fois)
docker compose exec backend python manage.py createsuperuser
```

| Service | Accès |
|---|---|
| Application (Nginx) | http://localhost:8080 |
| Frontend Vite direct | http://localhost:5173 |
| API Django | http://localhost:8080/api/ (docs : /api/docs/) |
| Console Stalwart | http://localhost:8180/admin (bootstrap) puis https://localhost:8443/admin |
| SMTP / Submission | :25, :587, :465 |
| IMAP(S) | :143, :993 |
| ManageSieve | :4190 |

## Architecture

```
frontend/       SPA Vue 3 (admin + webmail JMAP)
backend/        API Django (gestion domaines, comptes, synchro Stalwart)
infrastructure/ docker/, stalwart/, nginx/, scripts/, backups/
docs/           architecture, installation, api, security, deployment
```

PostgreSQL stocke les utilisateurs de la plateforme, les domaines et les
références des comptes. Les messages et métadonnées mail vivent dans Stalwart
(RocksDB) — pas de double stockage.

## Tests

```bash
docker compose exec backend pytest
docker compose exec frontend npm test
```

Voir `docs/installation.md` pour le détail et `docs/deployment.md` pour la
mise en production sur VPS.
