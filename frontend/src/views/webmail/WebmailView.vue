<script setup lang="ts">
import { onMounted, ref } from "vue";
import { useRouter } from "vue-router";

import { useAuthStore } from "@/stores/auth";
import { useMailStore } from "@/stores/mail";

import ComposeModal from "./ComposeModal.vue";
import FolderList from "./FolderList.vue";
import MailLogin from "./MailLogin.vue";
import MessageList from "./MessageList.vue";
import MessageView from "./MessageView.vue";

const mail = useMailStore();
const auth = useAuthStore();
const router = useRouter();
const composing = ref(false);
const replyContext = ref<{ subject?: string; to?: string; quote?: string } | null>(null);

onMounted(async () => {
  // Reconnexion automatique si les identifiants sont encore en sessionStorage
  if (!mail.connected && mail.address && mail.password) {
    try {
      await mail.connect();
    } catch {
      /* reste sur l'écran de connexion */
    }
  }
});

function openReply(email: unknown) {
  const e = email as { subject?: string; from?: { email: string }[]; preview?: string };
  replyContext.value = {
    subject: e.subject?.startsWith("Re:") ? e.subject : `Re: ${e.subject ?? ""}`,
    to: e.from?.[0]?.email ?? "",
    quote: e.preview ? `> ${e.preview.slice(0, 500)}` : "",
  };
  composing.value = true;
}

function openForward(email: unknown) {
  const e = email as { subject?: string; preview?: string };
  replyContext.value = {
    subject: e.subject?.startsWith("Fwd:") ? e.subject : `Fwd: ${e.subject ?? ""}`,
    quote: e.preview ? `\n> ${e.preview.slice(0, 500)}` : "",
  };
  composing.value = true;
}

function openCompose() {
  replyContext.value = null;
  composing.value = true;
}
</script>

<template>
  <div class="mx-auto max-w-7xl space-y-4 p-4 sm:p-8">
    <div class="flex items-center justify-between gap-3">
      <div class="flex min-w-0 items-center gap-3">
        <div
          v-if="mail.connected"
          class="flex h-11 w-11 shrink-0 items-center justify-center rounded-2xl bg-gradient-to-br from-brand-400 to-brand-600 text-lg font-bold text-white shadow-glow ring-2 ring-white/60"
        >
          {{ mail.address[0]?.toUpperCase() }}
        </div>
        <div class="min-w-0">
          <h1 class="truncate text-2xl font-bold tracking-tight text-slate-900 dark:text-white sm:text-3xl">Webmail</h1>
          <p v-if="mail.connected" class="truncate text-xs font-medium text-slate-500 dark:text-gray-400">
            {{ mail.address }}
          </p>
        </div>
      </div>
      <div class="flex shrink-0 items-center gap-3">
        <button
          v-if="auth.isAuthenticated"
          class="text-sm font-medium text-brand-600 hover:text-brand-700 dark:text-brand-400"
          @click="router.push({ name: 'dashboard' })"
        >
          ← Administration
        </button>
        <button
          v-if="mail.connected"
          class="text-sm text-gray-500 hover:text-gray-700"
          @click="mail.disconnect()"
        >
          {{ mail.address }} — changer de boîte
        </button>
      </div>
    </div>

    <MailLogin v-if="!mail.connected" />

    <div
      v-else
      class="card animate-scale-in flex h-[calc(100dvh-6.5rem)] flex-col overflow-hidden lg:h-[calc(100vh-10rem)] lg:flex-row"
    >
      <aside class="w-full shrink-0 overflow-x-auto border-b border-gray-200/60 bg-white/30 p-2 lg:w-56 lg:overflow-y-auto lg:border-b-0 lg:border-r lg:p-3 dark:border-gray-800 dark:bg-white/[0.02]">
        <FolderList />
      </aside>
      <!-- Mobile : la liste prend tout l'écran ; elle se cache quand un message est ouvert -->
      <section
        class="w-full min-h-0 flex-1 flex-col border-gray-200 dark:border-gray-800 lg:w-[38%] lg:flex-none lg:border-r"
        :class="[
          mail.selectedEmail ? 'hidden lg:flex' : 'flex border-b',
          mail.selectedEmail ? '' : 'max-lg:animate-slide-left',
        ]"
      >
        <MessageList @compose="openCompose" />
      </section>
      <!-- Mobile : le message ouvert prend tout l'écran ; desktop : toujours visible -->
      <section
        class="min-w-0 min-h-0 flex-1"
        :class="[
          mail.selectedEmail ? 'flex flex-col max-lg:animate-slide-right' : 'hidden lg:flex lg:flex-col',
        ]"
      >
        <MessageView @reply="openReply" @forward="openForward" />
      </section>
    </div>

    <ComposeModal
      v-if="composing"
      :reply-to="replyContext"
      @close="composing = false"
      @sent="mail.refresh()"
    />
  </div>
</template>
