<script setup lang="ts">
import { Paperclip, Star } from "@lucide/vue";
import { computed } from "vue";

import { useMailStore } from "@/stores/mail";

const mail = useMailStore();

const emit = defineEmits<{ compose: [] }>();

const items = computed(() => mail.emails);

function sender(email: { from?: { name?: string; email: string }[] }) {
  const f = email.from?.[0];
  return f?.name || f?.email || "(inconnu)";
}

function dateOf(iso: string) {
  const d = new Date(iso);
  const today = new Date();
  return d.toDateString() === today.toDateString()
    ? d.toLocaleTimeString("fr-FR", { hour: "2-digit", minute: "2-digit" })
    : d.toLocaleDateString("fr-FR", { day: "2-digit", month: "short" });
}
</script>

<template>
  <div class="flex h-full flex-col">
    <div class="flex items-center justify-between border-b border-gray-200 px-4 py-3 dark:border-gray-800">
      <div class="flex items-center gap-3">
        <button
          class="rounded-lg bg-brand-600 px-3 py-1.5 text-sm font-medium text-white"
          @click="emit('compose')"
        >
          Nouveau message
        </button>
        <button class="rounded-lg px-3 py-1.5 text-sm text-gray-500 hover:bg-gray-100 dark:hover:bg-gray-800" @click="mail.refresh()">
          Actualiser
        </button>
      </div>
      <span class="text-xs text-gray-400">{{ mail.total }} message(s)</span>
    </div>

    <div class="flex-1 overflow-y-auto">
      <p v-if="items.length === 0" class="p-6 text-sm text-gray-400">Aucun message.</p>
      <button
        v-for="e in items"
        :key="e.id"
        class="flex w-full items-start gap-3 border-b border-gray-100 px-4 py-3 text-left hover:bg-gray-50 dark:border-gray-800 dark:hover:bg-gray-800/50"
        :class="mail.selectedEmail?.id === e.id ? 'bg-brand-50 dark:bg-gray-800' : ''"
        @click="mail.openEmail(e.id)"
      >
        <div class="min-w-0 flex-1">
          <div class="flex items-center justify-between gap-2">
            <span class="truncate text-sm" :class="e.keywords?.$seen ? 'text-gray-600 dark:text-gray-300' : 'font-semibold'">
              {{ sender(e) }}
            </span>
            <span class="shrink-0 text-xs text-gray-400">{{ dateOf(e.receivedAt) }}</span>
          </div>
          <p class="truncate text-sm" :class="e.keywords?.$seen ? 'text-gray-500' : 'font-medium'">
            {{ e.subject || "(sans objet)" }}
          </p>
          <p class="truncate text-xs text-gray-400">{{ e.preview }}</p>
        </div>
        <div class="flex shrink-0 items-center gap-1 pt-1 text-gray-400">
          <Star v-if="e.keywords?.$flagged" class="h-4 w-4 fill-yellow-400 text-yellow-400" />
          <Paperclip v-if="e.hasAttachment" class="h-4 w-4" />
        </div>
      </button>
    </div>
  </div>
</template>
