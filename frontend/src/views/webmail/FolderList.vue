<script setup lang="ts">
import { Archive, File, Folder, Inbox, Pencil, Send, Trash2, TriangleAlert } from "@lucide/vue";

import { useMailStore } from "@/stores/mail";
import { folderLabel } from "@/utils/labels";

const mail = useMailStore();

const roleIcon: Record<string, typeof Inbox> = {
  inbox: Inbox,
  drafts: Pencil,
  sent: Send,
  trash: Trash2,
  junk: TriangleAlert,
  archive: Archive,
  templates: File,
};
</script>

<template>
  <nav class="stagger flex gap-1 lg:flex-col lg:space-y-1">
    <button
      v-for="mb in mail.mailboxes"
      :key="mb.id"
      class="flex shrink-0 items-center justify-between gap-2 whitespace-nowrap rounded-xl px-3 py-2 text-sm transition-all duration-150 hover:bg-white/70 hover:shadow-soft lg:w-full lg:hover:translate-x-0.5 dark:hover:bg-gray-800"
      :class="mb.id === mail.currentMailboxId
        ? 'bg-gradient-to-r from-brand-500 to-brand-600 font-semibold text-white shadow-glow lg:bg-none lg:bg-white/80 lg:font-medium lg:text-brand-700 lg:shadow-sm lg:ring-1 lg:ring-gray-200 dark:lg:bg-gray-800 dark:lg:text-brand-400 dark:lg:ring-gray-700'
        : 'bg-white/60 text-gray-600 dark:bg-white/5 dark:text-gray-300'"
      @click="mail.selectMailbox(mb.id)"
    >
      <span class="flex items-center gap-2">
        <component :is="roleIcon[mb.role ?? ''] ?? Folder" class="h-4 w-4" />
        {{ folderLabel(mb.name) }}
      </span>
      <span v-if="mb.unreadEmails" class="rounded-full bg-brand-600 px-2 py-0.5 text-xs font-medium text-white">
        {{ mb.unreadEmails }}
      </span>
    </button>
  </nav>
</template>
