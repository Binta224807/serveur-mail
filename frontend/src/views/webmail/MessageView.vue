<script setup lang="ts">
import { Archive, ArrowLeft, Forward, Reply, Trash2 } from "@lucide/vue";
import { computed } from "vue";

import { useMailStore } from "@/stores/mail";

const mail = useMailStore();
const emit = defineEmits<{ reply: [email: unknown]; forward: [email: unknown] }>();

const email = computed(() => mail.selectedEmail);

const body = computed(() =>
  email.value && mail.client ? mail.client.extractBody(email.value) : null,
);

function formatList(list?: { name?: string; email: string }[]) {
  return (list ?? []).map((a) => a.name || a.email).join(", ");
}

function sanitize(html: string): string {
  // Sanitisation minimale : suppression des scripts et handlers inline.
  const doc = new DOMParser().parseFromString(html, "text/html");
  doc.querySelectorAll("script, iframe, object, embed, form, link, meta").forEach((n) => n.remove());
  doc.querySelectorAll("*").forEach((el) => {
    for (const attr of [...el.attributes]) {
      if (attr.name.startsWith("on") || attr.name === "srcdoc") {
        el.removeAttribute(attr.name);
      }
    }
  });
  return doc.body.innerHTML;
}
</script>

<template>
  <div v-if="email" class="flex h-full flex-col">
    <div class="flex items-center gap-1 overflow-x-auto border-b border-gray-200 px-2 py-2 dark:border-gray-800 sm:gap-2 sm:px-4">
      <button
        class="flex shrink-0 items-center gap-1 rounded-xl px-2 py-2 text-sm font-medium text-brand-600 transition hover:bg-brand-50 lg:hidden dark:hover:bg-gray-800"
        @click="mail.selectedEmail = null"
      >
        <ArrowLeft class="h-4 w-4" /> Retour
      </button>
      <button
        class="flex shrink-0 items-center gap-1.5 rounded-xl px-3 py-2 text-sm font-medium text-slate-600 transition hover:bg-white/70 hover:text-brand-600 hover:shadow-soft dark:text-gray-300 dark:hover:bg-gray-800"
        @click="emit('reply', email)"
      >
        <Reply class="h-4 w-4" /> Répondre
      </button>
      <button
        class="flex items-center gap-1.5 rounded-xl px-3 py-2 text-sm font-medium text-slate-600 transition hover:bg-white/70 hover:text-brand-600 hover:shadow-soft dark:text-gray-300 dark:hover:bg-gray-800"
        @click="emit('forward', email)"
      >
        <Forward class="h-4 w-4" /> Transférer
      </button>
      <button
        v-if="mail.archive"
        class="flex items-center gap-1.5 rounded-xl px-3 py-2 text-sm font-medium text-slate-600 transition hover:bg-white/70 hover:text-brand-600 hover:shadow-soft dark:text-gray-300 dark:hover:bg-gray-800"
        @click="mail.moveTo([email.id], mail.archive.id)"
      >
        <Archive class="h-4 w-4" /> Archiver
      </button>
      <button
        class="flex items-center gap-1.5 rounded-xl px-3 py-2 text-sm font-medium text-red-500 transition hover:bg-red-50 dark:hover:bg-gray-800"
        @click="mail.removeEmails([email.id])"
      >
        <Trash2 class="h-4 w-4" /> Supprimer
      </button>
    </div>

    <div class="flex-1 overflow-y-auto p-6">
      <h2 class="text-lg font-semibold">{{ email.subject || "(sans objet)" }}</h2>
      <div class="mt-2 text-sm text-gray-500">
        <p>De : {{ formatList(email.from) }}</p>
        <p>À : {{ formatList(email.to) }}</p>
        <p v-if="email.cc?.length">Cc : {{ formatList(email.cc) }}</p>
        <p class="text-xs text-gray-400">
          {{ new Date(email.receivedAt).toLocaleString("fr-FR") }}
        </p>
      </div>

      <div class="mt-6 rounded-lg">
        <div v-if="body?.html" class="prose max-w-none text-sm" v-html="sanitize(body.content)" />
        <pre v-else class="whitespace-pre-wrap font-sans text-sm">{{ body?.content }}</pre>
      </div>

      <div v-if="email.attachments?.length" class="mt-6 border-t border-gray-200 pt-4 dark:border-gray-800">
        <p class="mb-2 text-sm font-medium">Pièces jointes</p>
        <a
          v-for="att in email.attachments"
          :key="att.blobId"
          :href="mail.client?.downloadUrl(att.blobId, att.name, att.type)"
          class="mr-3 inline-flex items-center gap-2 rounded-lg border border-gray-300 px-3 py-1.5 text-sm hover:bg-gray-50 dark:border-gray-700 dark:hover:bg-gray-800"
          download
        >
          {{ att.name }}
          <span class="text-xs text-gray-400">{{ Math.ceil(att.size / 1024) }} Ko</span>
        </a>
      </div>
    </div>
  </div>
  <div v-else class="flex h-full items-center justify-center text-sm text-gray-400">
    Sélectionnez un message
  </div>
</template>
