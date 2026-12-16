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
    <div class="flex items-center justify-between">
      <h1 class="text-3xl font-bold tracking-tight text-slate-900 dark:text-white">Webmail</h1>
      <div class="flex items-center gap-3">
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
      class="card animate-scale-in flex flex-col overflow-hidden lg:flex-row"
      style="height: calc(100vh - 10rem)"
    >
      <aside class="w-full shrink-0 overflow-x-auto border-b border-gray-200/60 bg-white/30 p-2 lg:w-56 lg:overflow-y-auto lg:border-b-0 lg:border-r lg:p-3 dark:border-gray-800 dark:bg-white/[0.02]">
        <FolderList />
      </aside>
      <section class="h-1/2 w-full shrink-0 border-b border-gray-200 lg:h-auto lg:w-[38%] lg:border-b-0 lg:border-r dark:border-gray-800">
        <MessageList @compose="openCompose" />
      </section>
      <section class="min-w-0 flex-1">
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
