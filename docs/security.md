# Sécurité

## Principes appliqués

- **Secrets** : variables d'environnement uniquement (`.env` gitignoré,
  `.env.example` sans valeurs réelles). Jamais exposés au frontend : les
  identifiants admin Stalwart restent côté backend.
- **Auth plateforme** : JWT (SimpleJWT, access 15 min / refresh 7 j,
  rotation). Suspension de compte vérifiée à la connexion.
- **Validation** : systématique côté backend (serializers DRF, regex de
  partie locale, contraintes d'unicité). Le frontend ne fait pas foi.
- **Webmail** : Basic auth JMAP direct vers Stalwart ; identifiants gardés
  en `sessionStorage` (pas de `localStorage`), jamais journalisés.
- **Sanitisation HTML** des messages affichés : suppression de
  `script/iframe/object/embed/form` et des attributs `on*`/`srcdoc` avant
  `v-html`.
- **Idempotence** : `ensure_domain` / `query_account` avant création —
  pas de doublon en cas de retry Celery.

## Points d'attention connus (MVP local)

- `STALWART_RECOVERY_ADMIN` est un credential à accès total permanent tant
  qu'il est dans l'environnement du conteneur — **à retirer en production**
  (créer un admin dédié + clé API à permissions limitées).
- Le certificat TLS de Stalwart est auto-signé en local ;
  `STALWART_VERIFY_TLS=false` côté backend, `proxy_ssl_verify off` côté Nginx.
- Throttling anti brute-force à ajouter (DRF throttle sur /auth/login/ +
  auto-ban Stalwart en prod).
- Protection CSRF : session Django non utilisée par le SPA (JWT en header) —
  vérifier la politique cookie si une auth par cookie est ajoutée.

## À durcir avant production

- DMARC `p=reject`, SPF `-all`, MTA-STS + TLS-RPT.
- 2FA TOTP sur les comptes admin.
- Restriction IP de la console Stalwart `/admin`.
- Sauvegardes chiffrées + rotation des secrets.
