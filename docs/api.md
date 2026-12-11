# API de la plateforme

Base : `/api/` — authentification JWT (Bearer) sauf endpoints publics.
Schéma OpenAPI complet : `/api/schema/` (Swagger UI : `/api/docs/`).

## Auth

| Méthode | Endpoint | Description |
|---|---|---|
| POST | `/api/auth/login/` | `{"email","password"}` → access + refresh + user |
| POST | `/api/auth/refresh/` | `{"refresh"}` → nouveau access |
| GET | `/api/auth/me/` | Profil de l'utilisateur connecté |

## Ressources (CRUD REST + actions)

| Endpoint | Actions supplémentaires |
|---|---|
| `/api/domains/` | `POST /{id}/check_dns/`, `GET /{id}/dns_instructions/`, `POST /{id}/suspend/`, `POST /{id}/activate/` |
| `/api/mailboxes/` | `POST /{id}/suspend/`, `activate/`, `reset_password/`, `set_quota/`, `GET /{id}/usage/` |
| `/api/aliases/` | CRUD — resynchronise les alias Stalwart à chaque écriture |
| `/api/users/` | CRUD utilisateurs plateforme + rôles |
| `/api/domain-assignments/` | Attribution domaines ↔ gestionnaires |
| `/api/audit-logs/` | Lecture seule, filtres action/acteur |
| `/api/dashboard/` | Compteurs + santé Stalwart |

## JMAP (webmail)

Le webmail n'utilise pas l'API Django pour les messages : il parle JMAP
(RFC 8620/8621) directement à Stalwart via `/jmap` et `/.well-known/jmap`
(Basic auth des identifiants de la boîte).

Méthodes de gestion utilisées par le backend (`urn:stalwart:jmap`) :
`x:Bootstrap/set`, `x:Domain/query|get|set`, `x:Account/query|get|set`.
