# Infrastructure de messagerie professionnelle — Analyse et architecture

**Projet :** serveur de messagerie d'entreprise (auto-hébergé)
**Domaine de travail :** `example.com` (placeholder — remplacer par le domaine réel)
**Phase :** 1 — Analyse des besoins et proposition d'architecture
**Date :** 2026-12-10

---

## 1. Synthèse du besoin

L'objectif est une infrastructure de messagerie **complète et autonome** :

- SMTP (Postfix) + IMAP (Dovecot) pour l'envoi/réception et la consultation
- Antispam (Rspamd), antivirus, SPF, DKIM, DMARC, TLS
- Webmail moderne et responsive + interface d'administration centralisée
- Gestion multi-domaines, comptes, alias, quotas
- Déploiement Docker sur VPS Ubuntu LTS
- Sauvegardes, supervision, haute maintenabilité

Point clé du cahier des charges : **ne pas réinventer la roue** — utiliser une
distribution de messagerie éprouvée plutôt qu'un assemblage maison.

## 2. Comparatif des solutions

| Solution | Base technique | Docker | Webmail | Admin UI | Maturité | Verdict |
|---|---|---|---|---|---|---|
| **Mailcow (dockerized)** | Postfix + Dovecot + Rspamd + MariaDB + Redis | Oui (natif) | SOGo | Oui (rôles admin/domaine) | Très mature, MAJ fréquentes | **Recommandé** |
| Mail-in-a-Box | Postfix + Dovecot + SpamAssassin | Non (install bare-metal) | Roundcube | Basique | Mature mais rigide | Limité (mono-machine, peu personnalisable) |
| iRedMail | Postfix + Dovecot + SpamAssassin | Non | Roundcube/SOGo | iRedAdmin | Mature | Bon, mais pas Docker-native |
| Stalwart Mail Server | Rust, tout-en-un (JMAP natif) | Oui | Webmail intégré | Oui | Jeune mais prometteur | Alternative moderne à suivre |

**Recommandation : Mailcow (dockerized).** Elle correspond point par point au
cahier des charges : Postfix, Dovecot, Rspamd, Redis, MariaDB, Docker Compose,
webmail SOGo (moderne, responsive, calendrier/carnet d'adresses/ActiveSync),
interface d'admin avec rôles, DKIM/SPF/DMARC intégrés, Let's Encrypt
automatique, fail2ban-like (netfilter), watchdog, outils de sauvegarde.

## 3. Architecture cible

```text
                        Internet
                            │
                    ┌───────▼────────┐
                    │  VPS Ubuntu    │
                    │  Pare-feu UFW  │
                    └───────┬────────┘
                            │ Docker Compose (réseau mailcow)
        ┌───────────────────┼───────────────────────────────┐
        │                   │                               │
  ┌─────▼─────┐      ┌──────▼──────┐                 ┌──────▼──────┐
  │  Postfix  │◄────►│   Rspamd    │                 │    Nginx    │
  │  (SMTP)   │      │ (antispam + │                 │ (reverse    │
  │ 25/465/587│      │  DKIM sign) │                 │  proxy TLS) │
  └─────┬─────┘      └─────────────┘                 └──────┬──────┘
        │                                                   │
  ┌─────▼─────┐      ┌─────────────┐                 ┌──────▼──────┐
  │  Dovecot  │◄────►│   MariaDB   │                 │    SOGo     │
  │ (IMAP/LMTP│      │ (comptes,   │                 │  (webmail + │
  │ 143/993/  │      │ domaines,   │                 │  calendrier,│
  │ 4190)     │      │ quotas, log)│                 │  contacts)  │
  └─────┬─────┘      └─────────────┘                 └─────────────┘
        │
  ┌─────▼──────────────────────────────────────────────────┐
  │ Volumes : maildir, base de données, clés DKIM, config   │
  └────────────────────────────────────────────────────────┘

  Services transverses : Redis (cache Rspamd), ClamAV/Olefy (antivirus,
  optionnel), Solr (recherche plein texte, optionnel), Unbound (résolveur
  DNS local), Acme (certificats LE), Netfilter (anti brute-force),
  Watchdog (auto-restart + alertes), PHP-FPM (interface d'admin Mailcow).
```

### Flux d'un mail entrant

1. `MX example.com → mail.example.com` — connexion SMTP sur port 25 (TLS via
   STARTTLS, vérification SPF/DKIM/DMARC par Rspamd).
2. Rspamd filtre (spam, virus via ClamAV, liste grise) → score/rejet.
3. Dovecot LMTP livre dans la maildir de l'utilisateur (filtres Sieve
   appliqués, dossier Spam).
4. Lecture via IMAP (993), webmail SOGo (443) ou ActiveSync mobile.

### Flux d'un mail sortant

1. Authentification sur submission (587) ou smtps (465) — jamais en clair.
2. Rspamd signe DKIM, Postfix applique rate-limit par utilisateur.
3. Livraison TLS vers les MX destinataires (Gmail, Outlook, …).

## 4. Interfaces et expositions

| Service | URL / port | Accès |
|---|---|---|
| Webmail SOGo | `https://mail.example.com/SOGo` | Utilisateurs |
| Admin Mailcow | `https://mail.example.com` (chemin admin) | Admins — 2FA TOTP obligatoire, restriction IP possible |
| IMAPS | `mail.example.com:993` | Clients mail |
| Submission | `mail.example.com:587` / `:465` | Clients mail |
| ManageSieve | `mail.example.com:4190` | Filtres (Thunderbird Sieve, etc.) |

Option : exposer SOGo sur `webmail.example.com` via un SAN supplémentaire
(mailcow gère plusieurs noms dans `ADDITIONAL_SAN`).

## 5. Plan DNS (à appliquer lors de la phase 4, après validation)

| Type | Nom | Valeur | Priorité |
|---|---|---|---|
| A | `mail.example.com` | IP du VPS | — |
| AAAA | `mail.example.com` | IPv6 (si dispo) | — |
| MX | `example.com` | `mail.example.com` | 10 |
| TXT | `example.com` | `v=spf1 mx ~all` (à durcir en `-all` après rodage) | — |
| TXT | `dkim._domainkey` | Clé générée par Mailcow (affichée dans l'admin) | — |
| TXT | `_dmarc` | `v=DMARC1; p=quarantine; rua=mailto:postmaster@example.com` puis `p=reject` | — |
| PTR | IP du VPS | `mail.example.com` (chez l'hébergeur VPS) | — |
| SRV | `_autodiscover._tcp` | `0 443 mail.example.com` (optionnel, Outlook) | — |
| CNAME | `autoconfig` / `autodiscover` | `mail.example.com` (optionnel) | — |
| CAA | `example.com` | `0 issue "letsencrypt.org"` (recommandé) | — |

## 6. Prérequis

### VPS (dimensionnement production)

| Ressource | Minimum | Recommandé (production, ~100–500 comptes) |
|---|---|---|
| CPU | 2 vCPU | 4 vCPU |
| RAM | 6 Go (avec Solr/ClamAV) | 8–16 Go |
| Disque | 40 Go SSD | 100–500 Go SSD/NVMe (selon quotas) |
| OS | Ubuntu 22.04 / 24.04 LTS | 24.04 LTS |
| Réseau | IPv4 fixe | IPv4 + IPv6 |

**Critères bloquants à vérifier avant tout achat :**

- [ ] **Port 25 sortant ouvert** — beaucoup d'hébergeurs le bloquent par
      défaut (OVH, Scaleway, AWS, GCP, Azure…) ; ouvrir un ticket si besoin.
- [ ] **rDNS/PTR configurable** vers `mail.example.com`.
- [ ] **IP propre** : pas en plage résidentielle/dynamique, absente des
      RBL principales (vérifier sur mxtoolbox.com), idéalement IP dédiée.
- [ ] IPv4 fixe dédiée (ne pas partager une IP mutualisée de SMTP).
- [ ] KVM/virtualisation complète (Docker OK — éviter les conteneurs LXC/OpenVZ
      où Docker est capricieux).

### Compte / accès

- [ ] Accès au registrar + zone DNS du domaine (édition MX/TXT/NS).
- [ ] Accès SSH root/sudo au VPS.
- [ ] Adresse e-mail externe pour les notifications (alertes watchdog,
      rapports DMARC).

## 7. Sécurité

- TLS partout : certificats Let's Encrypt auto-renouvelés (conteneur acme),
  TLS 1.2+, pas d'auth en clair (ports non chiffrés refusés).
- Authentification : mots de passe hashés (BLF-CRYPT par défaut Mailcow),
  option app-passwords, **2FA TOTP sur l'admin**.
- Anti brute-force : conteneur netfilter (fail2ban intégré) — bannissement
  iptables après échecs répétés sur SMTP/IMAP/SOGo/admin.
- SPF `~all` → `-all` après stabilisation ; DKIM 2048 bits ; DMARC
  `p=quarantine` → `p=reject`.
- Antispam Rspamd : greylisting, RBL, bayes, ratelimit par expéditeur.
- Antivirus ClamAV via olefy (optionnel — désactivable sur petites configs,
  à évaluer : protège des pièces jointes malveillantes).
- Pare-feu UFW : n'ouvrir que 22 (restreint), 25, 80, 443, 465, 587, 993,
  4190. **L'interface admin ne doit pas être exposée sans 2FA** ; idéalement
  restriction par IP ou VPN.
- Journalisation : logs Postfix/Dovecot/Rspamd centralisés, watchdog,
  historique de connexion visible dans l'admin (quarantaine des comptes
  compromis).

## 8. Sauvegardes et supervision

- **Backup** : `helper-scripts/backup_and_restore.sh` de Mailcow (dump
  maildir + DB + config + clés DKIM) → cron quotidien → copie externe
  (borg/restic vers stockage objet ou second serveur). **Test de
  restauration mensuel documenté.**
- **Monitoring** : watchdog Mailcow (redémarrage + alerte mail) ; complément
  léger recommandé : Netdata ou Uptime-Kuma pour CPU/RAM/disque, files
  d'attente Postfix (`mailq`), expiration certificats.
- **Alertes** : disque > 80 %, file d'attente anormale, bounce storms,
  bannissements répétés.

## 9. Plan de déploiement (rappel des phases)

1. ✅ Phase 1 — Analyse et architecture (ce document)
2. Phase 2 — Validation VPS (port 25, PTR, réputation IP) + accès DNS
3. Phase 3 — Installation Docker + Mailcow, création domaine/comptes
4. Phase 4 — DNS (A, MX, PTR, SPF, DKIM, DMARC) + durcissement
5. Phase 5 — Webmail SOGo (branding éventuel) + tests clients
6. Phase 6 — Rôles admin, politique de quotas, comptes initiaux
7. Phase 7 — Campagne de tests (checklist §8 du cahier des charges)
8. Phase 8 — Documentation exploitation + go-live + bascule MX

## 10. Décisions à valider

1. Solution : **Mailcow** (recommandé) — alternative Stalwart si préférence
   pour un serveur Rust tout-en-un plus léger.
2. VPS : fournisseur à choisir (port 25 + PTR indispensables).
3. Dimensionnement selon nombre de comptes et quotas cibles.
4. Migration : messagerie existante à importer (IMAP sync via imapsync) ou
   départ à zéro ?
