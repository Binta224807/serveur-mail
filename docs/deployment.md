# Déploiement sur VPS (Ubuntu Server LTS)

> ⚠️ Ne pas déployer sans autorisation explicite. Ce document prépare le passage.

## Prérequis hébergeur (bloquants)

- IP v4 fixe dédiée, **rDNS/PTR** configurable vers `mail.<domaine>`.
- **Port 25 ouvert** en entrée ET sortie (vérifier auprès de l'hébergeur,
  souvent bloqué par défaut — ticket support nécessaire).
- IP absente des RBL majeures (vérifier sur mxtoolbox.com).
- VM KVM complète (Docker OK) — éviter LXC/OpenVZ.
- Dimensionnement : 4 vCPU / 8–16 Go RAM / 100+ Go SSD selon quotas.

## Étapes

1. Provisionner le VPS Ubuntu 24.04 LTS, durcir SSH (clés, port non standard,
   fail2ban), installer Docker Engine + compose plugin.
2. Pointer `mail.<domaine>` (A/AAAA) vers l'IP, configurer le PTR.
3. Copier le dépôt, créer `.env` de production :
   - `DJANGO_DEBUG=false`, secrets forts, `STALWART_VERIFY_TLS=true`
   - **Retirer `STALWART_RECOVERY_ADMIN`** de l'environnement du conteneur
     (credential à accès total — réservé au local/recovery) et créer un vrai
     compte admin + clé API Stalwart.
4. `docker compose -f docker-compose.yml -f docker-compose.prod.yml up -d --build`
   L'image nginx (`infrastructure/docker/nginx-prod.Dockerfile`) build le
   frontend Vue en multi-stage et embarque `prod.conf` : un seul rebuild
   met à jour interface + proxy.
5. Bootstrap Stalwart avec `requestTlsCertificate: true` (Let's Encrypt ACME)
   et `defaultHostname = mail.<domaine>`.
6. DNS : MX, SPF (`v=spf1 mx ~all` puis `-all`), DKIM (clé générée par
   Stalwart), DMARC (`p=quarantine` puis `p=reject`), CAA.
7. Sauvegardes : script `infrastructure/backups/` (pg_dump + export RocksDB
   Stalwart) vers stockage externe, test de restauration documenté.

## Ports en production

| Port | Usage |
|---|---|
| 25 | SMTP (réception) |
| 465/587 | Submission |
| 993 | IMAPS |
| 995 | POP3S (si activé) |
| 443 | HTTPS : app, API, JMAP, webmail |
| 4190 | ManageSieve (si utilisé) |

Les ports internes (8000, 5173, 8080, 8443, 5432, 6379) restent fermés.

## Mise à jour après un `git pull`

```bash
git pull
docker compose -f docker-compose.yml -f docker-compose.prod.yml up -d --build
```

Le flag `--build` est **obligatoire** : le frontend est compilé dans
l'image nginx au build (les fichiers `dist/` ne sont pas sur l'hôte).
Sans lui, vous servez l'ancienne interface. Si le navigateur garde
l'ancienne version : Ctrl+F5 (les assets sont hashés, seul index.html
peut être mis en cache).

## Migration locale → VPS

Les volumes `stalwart-etc`, `stalwart-data` et `pgdata` sont migrables par
archive tar ; préférer un bootstrap neuf + imapsync pour les messages.
