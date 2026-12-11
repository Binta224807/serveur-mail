# Architecture technique

## Vue d'ensemble

```
                       ┌──────────────┐
   navigateur ────────►│ Nginx (:8080)│
                       └──┬───┬───┬───┘
              /           │   │    \jmap, /.well-known/jmap
             /            │    \
   ┌────────▼───┐  ┌──────▼───┐  ┌──────────────┐
   │ Frontend    │  │ Backend  │  │   Stalwart    │
   │ Vue 3/Vite  │  │ Django   │  │  SMTP/IMAP/   │
   │             │  │ +DRF     │  │  JMAP         │
   └────────────┘  └──┬───────┘  │  (RocksDB)    │
                      │          └──────────────┘
              ┌───────▼───┐ ┌────────┐  ▲
              │ PostgreSQL│ │ Redis  │  │ API JMAP de gestion
              └───────────┘ └────────┘  │ (x:Domain, x:Account)
                   ▲                     │
              ┌────┴─────────────┐
              │ Celery worker/beat│── tâches de synchro Stalwart
              └──────────────────┘
```

## Répartition des données

- **PostgreSQL** : utilisateurs de la plateforme, rôles, domaines, références
  des boîtes (`stalwart_account_id`), quotas configurés, audit, paramètres.
- **Stalwart (RocksDB)** : comptes mail, messages, pièces jointes, dossiers,
  métadonnées IMAP/JMAP. **Pas de double stockage des messages.**

## Synchronisation Django → Stalwart

Toute écriture sur `Domain`/`Mailbox`/`Alias` en base déclenche une tâche
Celery idempotente (`apps.stalwart.tasks`) :

1. `ensure_domain` — créé si absent (`x:Domain/query` puis `x:Domain/set`).
2. `create_account` — `x:Account/set` avec credential `Password`.
3. Quotas/alias — `x:Account/set` (update).

Les secrets Stalwart ne quittent jamais le backend (variables d'environnement).

## Webmail

Connexion JMAP directe navigateur → Stalwart (via Nginx `/jmap`), authentifiée
par les identifiants de la boîte (Basic auth). Distincte de la session
plateforme (JWT) : un utilisateur peut avoir une boîte sans compte
d'administration.
