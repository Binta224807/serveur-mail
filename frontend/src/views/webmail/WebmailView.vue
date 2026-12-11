<script setup lang="ts">
import { onMounted, ref } from "vue";

import { useMailStore } from "@/stores/mail";

import ComposeModal from "./ComposeModal.vue";
import FolderList from "./FolderList.vue";
import MailLogin from "./MailLogin.vue";
import MessageList from "./MessageList.vue";
import MessageView from "./MessageView.vue";

const mail = useMailStore();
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
  <div class="space-y-4">
    <div class="flex items-center justify-between">
      <h1 class="text-2xl font-semibold">Webmail</h1>
      <button
        v-if="mail.connected"
        class="text-sm text-gray-500 hover:text-gray-700"
        @click="mail.disconnect()"
      >
        {{ mail.address }} — changer de boîte
      </button>
    </div>

    <MailLogin v-if="!mail.connected" />

    <div
      v-else
      class="flex overflow-hidden rounded-2xl border border-gray-200 bg-white dark:border-gray-800 dark:bg-gray-900"
      style="height: calc(100vh - 12rem)"
    >
      <aside class="w-52 shrink-0 overflow-y-auto border-r border-gray-200 p-3 dark:border-gray-800">
        <FolderList />
      </aside>
      <section class="w-[38%] shrink-0 border-r border-gray-200 dark:border-gray-800">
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
