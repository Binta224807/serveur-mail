<script setup lang="ts">
import { Paperclip, X } from "@lucide/vue";
import { ref } from "vue";

import { useMailStore } from "@/stores/mail";

const mail = useMailStore();
const emit = defineEmits<{ close: []; sent: [] }>();

const props = defineProps<{
  replyTo?: { subject?: string; to?: string; quote?: string } | null;
}>();

const to = ref(props.replyTo?.to ?? "");
const cc = ref("");
const subject = ref(props.replyTo?.subject ?? "");
const text = ref(props.replyTo?.quote ? `\n\n${props.replyTo.quote}` : "");
const files = ref<File[]>([]);
const sending = ref(false);
const error = ref("");

function splitAddresses(value: string): string[] {
  return value
    .split(/[,\s;]+/)
    .map((s) => s.trim())
    .filter(Boolean);
}

function onFiles(e: Event) {
  const input = e.target as HTMLInputElement;
  files.value = [...files.value, ...(input.files ? [...input.files] : [])];
  input.value = "";
}

async function send() {
  if (!mail.client) return;
  error.value = "";
  sending.value = true;
  try {
    const attachments = [];
    for (const file of files.value) {
      const blob = await mail.client.uploadBlob(file);
      attachments.push({ ...blob, name: file.name });
    }
    await mail.client.sendEmail({
      from: mail.address,
      to: splitAddresses(to.value),
      cc: splitAddresses(cc.value),
      subject: subject.value,
      text: text.value,
      attachments: attachments.length ? attachments : undefined,
      draftsMailboxId: mail.drafts?.id,
      sentMailboxId: mail.sent?.id,
    });
    emit("sent");
    emit("close");
  } catch (e) {
    error.value = e instanceof Error ? e.message : "Échec de l'envoi.";
  } finally {
    sending.value = false;
  }
}
</script>

<template>
  <div
    class="animate-fade-in fixed inset-0 z-50 flex items-center justify-center bg-black/50 p-4 backdrop-blur-sm"
    @click.self="emit('close')"
  >
    <div class="animate-scale-in w-full max-w-2xl rounded-2xl border border-white/50 bg-white/85 shadow-2xl backdrop-blur-2xl dark:border-white/10 dark:bg-gray-900/85">
      <div class="flex items-center justify-between border-b border-gray-200 px-5 py-3 dark:border-gray-800">
        <h3 class="font-semibold">Nouveau message</h3>
        <button class="text-gray-400 transition hover:text-gray-600" @click="emit('close')"><X class="h-5 w-5" /></button>
      </div>

      <div class="space-y-3 p-5">
        <div class="flex items-center gap-2">
          <span class="w-14 text-sm text-gray-500">De</span>
          <span class="text-sm">{{ mail.address }}</span>
        </div>
        <div class="flex items-center gap-2">
          <label class="w-14 text-sm text-gray-500" for="to">À</label>
          <input
            id="to"
            v-model="to"
            required
            placeholder="bob@example.test"
            class="flex-1 rounded-lg border border-gray-300 bg-transparent px-3 py-1.5 text-sm dark:border-gray-700"
          />
        </div>
        <div class="flex items-center gap-2">
          <label class="w-14 text-sm text-gray-500" for="cc">Cc</label>
          <input
            id="cc"
            v-model="cc"
            class="flex-1 rounded-lg border border-gray-300 bg-transparent px-3 py-1.5 text-sm dark:border-gray-700"
          />
        </div>
        <div class="flex items-center gap-2">
          <label class="w-14 text-sm text-gray-500" for="subject">Objet</label>
          <input
            id="subject"
            v-model="subject"
            class="flex-1 rounded-lg border border-gray-300 bg-transparent px-3 py-1.5 text-sm dark:border-gray-700"
          />
        </div>
        <textarea
          v-model="text"
          rows="12"
          class="w-full rounded-lg border border-gray-300 bg-transparent px-3 py-2 text-sm dark:border-gray-700"
          placeholder="Votre message…"
        />

        <div class="flex items-center gap-3">
          <label class="flex cursor-pointer items-center gap-2 text-sm text-gray-500 hover:text-gray-700">
            <Paperclip class="h-4 w-4" /> Joindre
            <input type="file" multiple class="hidden" @change="onFiles" />
          </label>
          <span v-for="(f, i) in files" :key="i" class="rounded bg-gray-100 px-2 py-0.5 text-xs dark:bg-gray-800">
            {{ f.name }}
          </span>
        </div>

        <p v-if="error" class="text-sm text-red-600">{{ error }}</p>
      </div>

      <div class="flex justify-end gap-2 border-t border-gray-200 px-5 py-3 dark:border-gray-800">
        <button class="rounded-lg px-4 py-2 text-sm text-gray-600" @click="emit('close')">Annuler</button>
        <button
          class="rounded-lg bg-brand-600 px-4 py-2 text-sm font-medium text-white disabled:opacity-50"
          :disabled="sending || !to.trim()"
          @click="send"
        >
          {{ sending ? "Envoi…" : "Envoyer" }}
        </button>
      </div>
    </div>
  </div>
</template>
