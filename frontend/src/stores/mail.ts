import { defineStore } from "pinia";

import { JmapClient, type JmapEmail, type JmapMailbox } from "@/services/jmap";

/** Session webmail : identifiants de la boîte, distincts du JWT plateforme. */
export const useMailStore = defineStore("mail", {
  state: () => ({
    address: sessionStorage.getItem("mail_address") ?? "",
    password: sessionStorage.getItem("mail_password") ?? "",
    client: null as JmapClient | null,
    mailboxes: [] as JmapMailbox[],
    currentMailboxId: "",
    emails: [] as JmapEmail[],
    total: 0,
    selectedEmail: null as JmapEmail | null,
    selectedIds: [] as string[],
    searchQuery: "",
    loading: false,
    error: "",
  }),
  getters: {
    connected: (s) => Boolean(s.client),
    inbox: (s) => s.mailboxes.find((m) => m.role === "inbox"),
    drafts: (s) => s.mailboxes.find((m) => m.role === "drafts"),
    sent: (s) => s.mailboxes.find((m) => m.role === "sent"),
    trash: (s) => s.mailboxes.find((m) => m.role === "trash"),
    spam: (s) => s.mailboxes.find((m) => m.role === "junk"),
    archive: (s) => s.mailboxes.find((m) => m.role === "archive"),
    otherMailboxes: (s) => s.mailboxes.filter((m) => !m.role),
  },
  actions: {
    async connect() {
      if (!this.address || !this.password) return;
      this.error = "";
      this.loading = true;
      try {
        const client = new JmapClient(this.address, this.password);
        await client.connect();
        this.client = client;
        this.mailboxes = await client.getMailboxes();
        if (this.inbox) await this.selectMailbox(this.inbox.id);
      } catch (e) {
        this.error = "Connexion à la boîte impossible (identifiants ?).";
        this.client = null;
        throw e;
      } finally {
        this.loading = false;
      }
    },
    async login(address: string, password: string) {
      this.address = address;
      this.password = password;
      await this.connect();
      sessionStorage.setItem("mail_address", address);
      sessionStorage.setItem("mail_password", password);
    },
    disconnect() {
      this.client = null;
      this.address = "";
      this.password = "";
      this.mailboxes = [];
      this.emails = [];
      this.selectedEmail = null;
      this.selectedIds = [];
      this.searchQuery = "";
      sessionStorage.removeItem("mail_address");
      sessionStorage.removeItem("mail_password");
    },
    async selectMailbox(id: string) {
      if (!this.client) return;
      this.currentMailboxId = id;
      this.selectedEmail = null;
      this.selectedIds = [];
      this.searchQuery = "";
      const { ids, total } = await this.client.listEmails(id);
      this.total = total;
      this.emails = await this.client.getEmails(ids);
    },
    async refresh() {
      if (!this.client || !this.currentMailboxId) return;
      this.mailboxes = await this.client.getMailboxes();
      const { ids, total } = await this.client.listEmails(
        this.currentMailboxId,
        0,
        50,
        this.searchQuery,
      );
      this.total = total;
      this.emails = await this.client.getEmails(ids);
    },
    async search(text: string) {
      this.searchQuery = text.trim();
      this.selectedIds = [];
      await this.refresh();
    },
    // --- Sélection multiple -----------------------------------------------
    toggleSelect(id: string) {
      const i = this.selectedIds.indexOf(id);
      if (i >= 0) this.selectedIds.splice(i, 1);
      else this.selectedIds.push(id);
    },
    toggleSelectAll() {
      this.selectedIds =
        this.selectedIds.length === this.emails.length
          ? []
          : this.emails.map((e) => e.id);
    },
    async bulkMarkRead(read = true) {
      if (!this.client || !this.selectedIds.length) return;
      await this.client.markRead([...this.selectedIds], read);
      this.selectedIds = [];
      await this.refresh();
    },
    async bulkFlag(flagged = true) {
      if (!this.client || !this.selectedIds.length) return;
      await this.client.setKeywords([...this.selectedIds], {
        $flagged: flagged ? true : null,
      });
      this.selectedIds = [];
      await this.refresh();
    },
    async bulkMove(mailboxId: string) {
      if (!mailboxId) return;
      const ids = [...this.selectedIds];
      this.selectedIds = [];
      await this.moveTo(ids, mailboxId);
    },
    async bulkRemove() {
      const ids = [...this.selectedIds];
      this.selectedIds = [];
      await this.removeEmails(ids);
    },
    async openEmail(id: string) {
      if (!this.client) return;
      this.selectedEmail = await this.client.getEmailBody(id);
      const isUnread = !this.selectedEmail.keywords?.$seen;
      if (isUnread) {
        await this.client.markRead([id]);
        const local = this.emails.find((e) => e.id === id);
        if (local) local.keywords = { ...local.keywords, $seen: true };
        const mb = this.mailboxes.find((m) => m.id === this.currentMailboxId);
        if (mb && mb.unreadEmails > 0) mb.unreadEmails -= 1;
      }
    },
    async removeEmails(ids: string[]) {
      if (!this.client) return;
      await this.client.deleteEmails(ids, this.trash?.id ?? null);
      this.selectedEmail = null;
      await this.refresh();
    },
    async moveTo(ids: string[], mailboxId: string) {
      if (!this.client) return;
      await this.client.moveEmails(ids, mailboxId);
      this.selectedEmail = null;
      await this.refresh();
    },
  },
});
