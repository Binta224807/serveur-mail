/**
 * Client JMAP (RFC 8620/8621) pour le webmail.
 * Communique directement avec Stalwart via le proxy /jmap.
 * Authentification : Basic (identifiants de la boîte mail).
 */

import axios, { type AxiosInstance } from "axios";

export interface JmapSession {
  apiUrl: string;
  downloadUrl: string;
  uploadUrl: string;
  capabilities: Record<string, unknown>;
  accounts: Record<string, { name: string; isPersonal: boolean }>;
  primaryAccounts: Record<string, string>;
  username: string;
}

export interface JmapMailbox {
  id: string;
  name: string;
  role: string | null;
  totalEmails: number;
  unreadEmails: number;
  sortOrder: number;
  parentId: string | null;
}

export interface EmailAddress {
  name?: string;
  email: string;
}

export interface JmapEmail {
  id: string;
  blobId: string;
  threadId: string;
  mailboxIds: Record<string, boolean>;
  subject: string;
  from?: EmailAddress[];
  to?: EmailAddress[];
  cc?: EmailAddress[];
  receivedAt: string;
  sentAt: string;
  preview: string;
  hasAttachment: boolean;
  keywords?: Record<string, boolean>;
  size: number;
  textBody?: { partId: string; type: string }[];
  htmlBody?: { partId: string; type: string }[];
  attachments?: { blobId: string; name: string; type: string; size: number }[];
  bodyValues?: Record<string, { value: string; isTruncated?: boolean }>;
}

const JMAP_MAIL = "urn:ietf:params:jmap:mail";
const JMAP_SUBMISSION = "urn:ietf:params:jmap:submission";
const JMAP_CORE = "urn:ietf:params:jmap:core";

/** Plafond de upload annoncé par Stalwart (session JMAP), en octets. */
const DEFAULT_MAX_UPLOAD = 50 * 1024 * 1024;
/** Débit minimal supposé pour dimensionner le timeout d'upload (~150 Ko/s). */
const MIN_UPLOAD_KBPS = 150;
const UPLOAD_TIMEOUT_MIN = 120_000;
const UPLOAD_TIMEOUT_MAX = 600_000;

/** Timeout d'upload proportionné à la taille : un gros fichier sur une
 * connexion lente dispose de plusieurs minutes au lieu des 30 s par défaut. */
export function uploadTimeoutFor(size: number): number {
  const estimated = Math.ceil((size / 1024 / MIN_UPLOAD_KBPS) * 1000);
  return Math.min(UPLOAD_TIMEOUT_MAX, Math.max(UPLOAD_TIMEOUT_MIN, estimated));
}

/** Message d'erreur compréhensible en français pour un échec d'upload. */
export function uploadErrorMessage(e: unknown): string {
  if (axios.isAxiosError(e)) {
    const status = e.response?.status;
    if (status === 413) {
      return "Fichier refusé : taille supérieure à la limite autorisée par le serveur.";
    }
    if (status === 401 || status === 403) {
      return "Authentification refusée par le serveur mail — reconnectez-vous.";
    }
    if (e.code === "ECONNABORTED" || /timeout/i.test(e.message)) {
      return "Délai d'envoi dépassé — connexion trop lente ou fichier trop volumineux.";
    }
    if (!e.response) {
      return "Problème réseau pendant l'envoi du fichier — vérifiez votre connexion.";
    }
    return `Échec de l'envoi du fichier (erreur ${status}).`;
  }
  return e instanceof Error ? e.message : "Échec de l'envoi du fichier.";
}

export class JmapClient {
  private http: AxiosInstance;
  session: JmapSession | null = null;
  accountId = "";

  constructor(username: string, password: string) {
    this.http = axios.create({
      headers: {
        Authorization: `Basic ${btoa(`${username}:${password}`)}`,
        "Content-Type": "application/json",
      },
      timeout: 30_000,
    });
  }

  /** Découverte de session JMAP (valide les identifiants au passage). */
  async connect(): Promise<JmapSession> {
    const { data } = await this.http.get<JmapSession>("/.well-known/jmap");
    // Stalwart annonce ses URLs internes (https://localhost:8443…) :
    // on les ramène en chemins relatifs pour passer par le proxy /jmap.
    // NB : on ne passe PAS par new URL() qui encoderait les accolades
    // des placeholders {accountId}/{blobId}/{name}/{type}.
    const rel = (u?: string) =>
      u?.replace(/^[a-z][a-z0-9+.-]*:\/\/[^/]+/i, "") || u;
    this.session = {
      ...data,
      apiUrl: rel(data.apiUrl) ?? "/jmap/",
      downloadUrl: rel(data.downloadUrl) ?? "",
      uploadUrl: rel(data.uploadUrl) ?? "",
    };
    this.accountId =
      data.primaryAccounts?.[JMAP_MAIL] ?? Object.keys(data.accounts)[0] ?? "";
    return this.session;
  }

  async call<T = unknown>(method: string, args: Record<string, unknown>): Promise<T> {
    const { data } = await this.http.post("/jmap/", {
      using: [JMAP_CORE, JMAP_MAIL, JMAP_SUBMISSION],
      methodCalls: [[method, args, "c1"]],
    });
    const [name, body] = data.methodResponses[0];
    if (name === "error") {
      throw new Error(`${body.type}: ${body.description ?? ""}`);
    }
    return body as T;
  }

  /** Plusieurs appels dans une même requête JMAP. */
  async callAll(
    calls: [string, Record<string, unknown>][],
  ): Promise<Record<string, unknown>[]> {
    const { data } = await this.http.post("/jmap/", {
      using: [JMAP_CORE, JMAP_MAIL, JMAP_SUBMISSION],
      methodCalls: calls.map((c, i) => [c[0], c[1], `c${i + 1}`]),
    });
    return data.methodResponses.map(([, body]: [string, unknown, string]) => body);
  }

  // --- Dossiers -----------------------------------------------------------

  async getMailboxes(): Promise<JmapMailbox[]> {
    const res = await this.call<{ list: JmapMailbox[] }>("Mailbox/get", {
      accountId: this.accountId,
      ids: null,
    });
    return res.list.sort((a, b) => a.sortOrder - b.sortOrder);
  }

  // --- Messages ------------------------------------------------------------

  async listEmails(mailboxId: string, position = 0, limit = 50, text = "") {
    const filter: Record<string, unknown> = {};
    if (mailboxId) filter.inMailbox = mailboxId;
    if (text) filter.text = text;
    const res = await this.call<{ total: number; ids: string[] }>("Email/query", {
      accountId: this.accountId,
      filter,
      sort: [{ property: "receivedAt", isAscending: false }],
      position,
      limit,
    });
    return res;
  }

  async getEmails(ids: string[]): Promise<JmapEmail[]> {
    if (ids.length === 0) return [];
    const res = await this.call<{ list: JmapEmail[] }>("Email/get", {
      accountId: this.accountId,
      ids,
      properties: [
        "id",
        "blobId",
        "threadId",
        "mailboxIds",
        "subject",
        "from",
        "to",
        "cc",
        "receivedAt",
        "sentAt",
        "preview",
        "hasAttachment",
        "keywords",
        "size",
      ],
    });
    return res.list;
  }

  async getEmailBody(id: string): Promise<JmapEmail> {
    const res = await this.call<{ list: JmapEmail[] }>("Email/get", {
      accountId: this.accountId,
      ids: [id],
      properties: [
        "id",
        "subject",
        "from",
        "to",
        "cc",
        "receivedAt",
        "sentAt",
        "textBody",
        "htmlBody",
        "attachments",
        "bodyValues",
        "keywords",
        "mailboxIds",
      ],
      fetchTextBodyValues: true,
      maxBodyValueBytes: 1_000_000,
    });
    return res.list[0];
  }

  /** Corps texte ou HTML résolu depuis bodyValues. */
  extractBody(email: JmapEmail): { html: boolean; content: string } {
    const htmlPart = email.htmlBody?.[0];
    if (htmlPart && email.bodyValues?.[htmlPart.partId]) {
      return { html: true, content: email.bodyValues[htmlPart.partId].value };
    }
    const textPart = email.textBody?.[0];
    if (textPart && email.bodyValues?.[textPart.partId]) {
      return { html: false, content: email.bodyValues[textPart.partId].value };
    }
    return { html: false, content: email.preview ?? "" };
  }

  // --- Actions sur les messages ---------------------------------------------

  async setKeywords(ids: string[], keywords: Record<string, boolean | null>) {
    const update: Record<string, Record<string, unknown>> = {};
    for (const id of ids) {
      const patch: Record<string, unknown> = {};
      for (const [k, v] of Object.entries(keywords)) {
        patch[`keywords/${k}`] = v;
      }
      update[id] = patch;
    }
    return this.call("Email/set", { accountId: this.accountId, update });
  }

  async markRead(ids: string[], read = true) {
    return this.setKeywords(ids, { $seen: read ? true : null });
  }

  async moveEmails(ids: string[], mailboxId: string) {
    const update: Record<string, Record<string, unknown>> = {};
    for (const id of ids) update[id] = { mailboxIds: { [mailboxId]: true } };
    return this.call("Email/set", { accountId: this.accountId, update });
  }

  async deleteEmails(ids: string[], trashId: string | null) {
    if (trashId) return this.moveEmails(ids, trashId);
    return this.call("Email/set", { accountId: this.accountId, destroy: ids });
  }

  /** Taille max par fichier acceptée par Stalwart (session JMAP). */
  get maxUploadBytes(): number {
    const caps = this.session?.capabilities?.[JMAP_CORE] as
      | { maxSizeUpload?: number }
      | undefined;
    return caps?.maxSizeUpload ?? DEFAULT_MAX_UPLOAD;
  }

  // --- Envoi -----------------------------------------------------------------

  async uploadBlob(
    file: File | Blob,
    options: {
      onProgress?: (percent: number) => void;
      signal?: AbortSignal;
    } = {},
  ): Promise<{ blobId: string; type: string; size: number }> {
    // decodeURIComponent au cas où les accolades seraient percent-encodées
    const url = decodeURIComponent(
      this.session?.uploadUrl ?? "/upload/{accountId}/",
    ).replace("{accountId}", this.accountId);
    const { data } = await this.http.post(url, file, {
      headers: { "Content-Type": file.type || "application/octet-stream" },
      timeout: uploadTimeoutFor(file.size),
      signal: options.signal,
      onUploadProgress: (e) => {
        if (e.total) options.onProgress?.(Math.round((e.loaded / e.total) * 100));
      },
    });
    return data;
  }

  downloadUrl(blobId: string, name: string, type = "application/octet-stream") {
    const tpl = decodeURIComponent(
      this.session?.downloadUrl ?? "/download/{accountId}/{blobId}/{name}",
    );
    return tpl
      .replace("{accountId}", this.accountId)
      .replace("{blobId}", blobId)
      .replace("{name}", encodeURIComponent(name))
      .replace("{type}", encodeURIComponent(type));
  }

  /**
   * Télécharge une pièce jointe. Stalwart exige une authentification sur
   * /jmap/download/ : un simple <a href> renverrait 401. On passe donc par
   * axios (en-têtes Basic déjà configurés) puis on déclenche le téléchargement
   * via une URL objet.
   */
  async downloadBlob(
    blobId: string,
    name: string,
    type = "application/octet-stream",
  ): Promise<void> {
    const { data } = await this.http.get<Blob>(
      this.downloadUrl(blobId, name, type),
      { responseType: "blob" },
    );
    const url = URL.createObjectURL(data);
    const a = document.createElement("a");
    a.href = url;
    a.download = name;
    document.body.appendChild(a);
    a.click();
    a.remove();
    URL.revokeObjectURL(url);
  }

  /** Première identité d'envoi du compte (requis par EmailSubmission). */
  async getIdentityId(): Promise<string> {
    const res = await this.call<{ list: { id: string }[] }>("Identity/get", {
      accountId: this.accountId,
      ids: null,
    });
    if (!res.list.length) throw new Error("Aucune identité d'envoi disponible.");
    return res.list[0].id;
  }

  async sendEmail(draft: {
    from: string;
    to: string[];
    cc?: string[];
    bcc?: string[];
    subject: string;
    text: string;
    attachments?: { blobId: string; name: string; type: string; size: number }[];
    draftsMailboxId?: string;
    sentMailboxId?: string;
  }) {
    const mailboxIds: Record<string, boolean> = {};
    if (draft.draftsMailboxId) mailboxIds[draft.draftsMailboxId] = true;

    const emailObject: Record<string, unknown> = {
      mailboxIds,
      from: [{ email: draft.from }],
      to: draft.to.map((email) => ({ email })),
      subject: draft.subject,
      textBody: [{ partId: "text", type: "text/plain" }],
      bodyValues: { text: { value: draft.text } },
      attachments: draft.attachments?.map((a) => ({
        blobId: a.blobId,
        type: a.type,
        name: a.name,
        disposition: "attachment",
      })),
    };
    if (draft.cc?.length) emailObject.cc = draft.cc.map((email) => ({ email }));
    if (draft.bcc?.length) emailObject.bcc = draft.bcc.map((email) => ({ email }));

    const rcptTo = [...draft.to, ...(draft.cc ?? []), ...(draft.bcc ?? [])].map(
      (email) => ({ email }),
    );

    const identityId = await this.getIdentityId();

    const results = await this.callAll([
      ["Email/set", { accountId: this.accountId, create: { draft: emailObject } }],
      [
        "EmailSubmission/set",
        {
          accountId: this.accountId,
          create: {
            submission: {
              emailId: "#draft",
              identityId,
              envelope: {
                mailFrom: { email: draft.from },
                rcptTo,
              },
            },
          },
          // Après envoi : déplacer le brouillon vers Envoyés si fourni
          ...(draft.sentMailboxId
            ? {
                onSuccessUpdateEmail: {
                  "#submission": {
                    [`mailboxIds/${draft.draftsMailboxId}`]: null,
                    [`mailboxIds/${draft.sentMailboxId}`]: true,
                  },
                },
              }
            : {}),
        },
      ],
    ]);

    const created = (results[0] as { created?: Record<string, { id: string }> }).created;
    const submitted = (
      results[1] as { created?: Record<string, unknown>; notCreated?: Record<string, { description?: string }> }
    );
    if (!created?.draft) {
      throw new Error("Création du brouillon refusée par le serveur.");
    }
    if (!submitted.created?.submission) {
      const err = Object.values(submitted.notCreated ?? {})[0];
      throw new Error(err?.description ?? "Envoi refusé par le serveur.");
    }
    return { emailId: created.draft.id };
  }
}
