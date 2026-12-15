/** Libellés français partagés. */

export const roleLabels: Record<string, string> = {
  super_admin: "Super administrateur",
  admin: "Administrateur",
  domain_manager: "Gestionnaire de domaine",
  user: "Utilisateur",
};

export function roleLabel(role?: string | null): string {
  if (!role) return "";
  return roleLabels[role] ?? role;
}

/** Les noms de dossiers viennent de Stalwart en anglais. */
const folderLabels: Record<string, string> = {
  Inbox: "Boîte de réception",
  Sent: "Éléments envoyés",
  "Sent Items": "Éléments envoyés",
  Drafts: "Brouillons",
  Trash: "Corbeille",
  "Deleted Items": "Corbeille",
  Junk: "Courrier indésirable",
  Spam: "Courrier indésirable",
  Archive: "Archives",
  Templates: "Modèles",
  Outbox: "Boîte d'envoi",
};

export function folderLabel(name?: string | null): string {
  if (!name) return "";
  return folderLabels[name] ?? name;
}
