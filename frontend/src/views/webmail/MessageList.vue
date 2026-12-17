<script setup lang="ts">
import {
  Archive,
  Inbox,
  MailOpen,
  Mail,
  Paperclip,
  PenSquare,
  Search,
  Star,
  Trash2,
  X,
} from "@lucide/vue";
import { computed, ref, watch } from "vue";

import { useMailStore } from "@/stores/mail";

const mail = useMailStore();

const emit = defineEmits<{ compose: [] }>();

const items = computed(() => mail.emails);
const allSelected = computed(
  () => items.value.length > 0 && mail.selectedIds.length === items.value.length,
);
const query = ref("");

let debounce: ReturnType<typeof setTimeout> | undefined;
watch(query, (q) => {
  clearTimeout(debounce);
  debounce = setTimeout(() => mail.search(q), 300);
});

function clearSearch() {
  query.value = "";
}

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
    <div class="flex items-center gap-2 border-b border-gray-200 px-4 py-3 dark:border-gray-800">
      <button
        class="flex items-center gap-1.5 rounded-xl bg-gradient-to-b from-brand-400 to-brand-600 px-4 py-2 text-sm font-semibold text-white shadow-glow transition hover:brightness-110 active:scale-[0.97]"
        @click="emit('compose')"
      >
        <PenSquare class="h-4 w-4" /> Nouveau
      </button>
      <button
        class="rounded-xl p-2 text-slate-400 transition hover:bg-white/70 hover:text-slate-600 hover:shadow-soft dark:hover:bg-gray-800"
        title="Actualiser"
        @click="mail.refresh()"
      >
        Actualiser
      </button>
      <div class="relative ml-auto">
        <Search class="pointer-events-none absolute left-2.5 top-2 h-4 w-4 text-gray-400" />
        <input
          v-model="query"
          type="search"
          placeholder="Rechercher…"
          class="input w-36 py-1.5 pl-8 pr-7 !text-xs sm:w-44"
        />
        <button
          v-if="query"
          class="absolute right-1.5 top-1.5 rounded p-0.5 text-gray-400 hover:text-gray-600"
          @click="clearSearch"
        >
          <X class="h-4 w-4" />
        </button>
      </div>
    </div>

    <!-- Barre d'actions groupées -->
    <div
      v-if="mail.selectedIds.length"
      class="animate-fade-in flex items-center gap-1 border-b border-gray-200 bg-brand-50/50 px-4 py-2 dark:border-gray-800 dark:bg-gray-800/50"
    >
      <span class="mr-2 text-xs font-medium text-gray-600 dark:text-gray-300">
        {{ mail.selectedIds.length }} sélectionné(s)
      </span>
      <button
        class="rounded p-1.5 text-gray-600 hover:bg-gray-200 dark:text-gray-300 dark:hover:bg-gray-700"
        title="Marquer comme lu"
        @click="mail.bulkMarkRead(true)"
      >
        <MailOpen class="h-4 w-4" />
      </button>
      <button
        class="rounded p-1.5 text-gray-600 hover:bg-gray-200 dark:text-gray-300 dark:hover:bg-gray-700"
        title="Marquer comme non lu"
        @click="mail.bulkMarkRead(false)"
      >
        <Mail class="h-4 w-4" />
      </button>
      <button
        class="rounded p-1.5 text-gray-600 hover:bg-gray-200 dark:text-gray-300 dark:hover:bg-gray-700"
        title="Ajouter une étoile"
        @click="mail.bulkFlag(true)"
      >
        <Star class="h-4 w-4" />
      </button>
      <button
        v-if="mail.archive"
        class="rounded p-1.5 text-gray-600 hover:bg-gray-200 dark:text-gray-300 dark:hover:bg-gray-700"
        title="Archiver"
        @click="mail.bulkMove(mail.archive.id)"
      >
        <Archive class="h-4 w-4" />
      </button>
      <button
        class="rounded p-1.5 text-red-600 hover:bg-red-100 dark:hover:bg-gray-700"
        title="Supprimer"
        @click="mail.bulkRemove()"
      >
        <Trash2 class="h-4 w-4" />
      </button>
      <button
        class="ml-auto rounded p-1.5 text-gray-400 hover:text-gray-600"
        title="Tout désélectionner"
        @click="mail.selectedIds = []"
      >
        <X class="h-4 w-4" />
      </button>
    </div>

    <div class="stagger flex-1 overflow-y-auto">
      <div class="flex items-center gap-3 border-b border-gray-100 px-4 py-2 dark:border-gray-800">
        <input
          type="checkbox"
          :checked="allSelected"
          class="h-4 w-4 rounded border-gray-300"
          title="Tout sélectionner"
          @change="mail.toggleSelectAll()"
        />
        <span class="text-xs text-gray-400">{{ mail.total }} message(s)</span>
      </div>
      <div v-if="items.length === 0" class="flex flex-col items-center gap-3 p-12 text-center">
        <div class="flex h-16 w-16 items-center justify-center rounded-3xl bg-gradient-to-br from-brand-100 to-brand-50 text-brand-400 dark:from-brand-500/20 dark:to-brand-500/5">
          <Inbox class="h-8 w-8" />
        </div>
        <p class="text-sm font-medium text-gray-500 dark:text-gray-400">
          {{ mail.searchQuery ? "Aucun résultat pour cette recherche." : "Tout est calme ici — aucun message." }}
        </p>
      </div>
      <div
        v-for="e in items"
        :key="e.id"
        class="flex w-full items-start gap-3 border-b border-gray-100 px-4 py-3 transition-colors duration-150 hover:bg-gray-50 dark:border-gray-800 dark:hover:bg-gray-800/50"
        :class="mail.selectedEmail?.id === e.id ? 'bg-brand-50/80 dark:bg-gray-800' : ''"
      >
        <input
          type="checkbox"
          :checked="mail.selectedIds.includes(e.id)"
          class="mt-1 h-4 w-4 shrink-0 rounded border-gray-300"
          @click.stop
          @change="mail.toggleSelect(e.id)"
        />
        <button class="min-w-0 flex-1 text-left" @click="mail.openEmail(e.id)">
          <div class="flex items-center justify-between gap-2">
            <span class="flex min-w-0 items-center gap-1.5 truncate text-sm" :class="e.keywords?.$seen ? 'text-gray-600 dark:text-gray-300' : 'font-semibold'">
              <span v-if="!e.keywords?.$seen" class="animate-pulse-dot h-2 w-2 shrink-0 rounded-full bg-brand-600" />
              {{ sender(e) }}
            </span>
            <span class="shrink-0 text-xs text-gray-400">{{ dateOf(e.receivedAt) }}</span>
          </div>
          <p class="truncate text-sm" :class="e.keywords?.$seen ? 'text-gray-500' : 'font-medium'">
            {{ e.subject || "(sans objet)" }}
          </p>
          <p class="truncate text-xs text-gray-400">{{ e.preview }}</p>
        </button>
        <div class="flex shrink-0 items-center gap-1 pt-1 text-gray-400">
          <Star v-if="e.keywords?.$flagged" class="h-4 w-4 fill-yellow-400 text-yellow-400" />
          <Paperclip v-if="e.hasAttachment" class="h-4 w-4" />
        </div>
      </div>
    </div>
  </div>
</template>
