<script setup lang="ts">
import {
  FileText,
  Image as ImageIcon,
  Loader2,
  Paperclip,
  RotateCcw,
  X,
} from "@lucide/vue";
import { computed, onBeforeUnmount, ref } from "vue";

import {
  uploadErrorMessage,
} from "@/services/jmap";
import { useMailStore } from "@/stores/mail";
import { formatSize } from "@/utils/format";

const mail = useMailStore();
const emit = defineEmits<{ close: []; sent: [] }>();

const props = defineProps<{
  replyTo?: { subject?: string; to?: string; quote?: string } | null;
}>();

const to = ref(props.replyTo?.to ?? "");
const cc = ref("");
const subject = ref(props.replyTo?.subject ?? "");
const text = ref(props.replyTo?.quote ? `\n\n${props.replyTo.quote}` : "");
const sending = ref(false);
const error = ref("");

type AttachmentStatus = "uploading" | "done" | "error";

interface PendingAttachment {
  id: number;
  file: File;
  name: string;
  size: number;
  type: string;
  ext: string;
  status: AttachmentStatus;
  progress: number;
  blobId: string;
  error: string;
  controller: AbortController | null;
}

const attachments = ref<PendingAttachment[]>([]);
let nextId = 0;

const maxUploadMB = computed(() =>
  mail.client ? Math.floor(mail.client.maxUploadBytes / (1024 * 1024)) : 50,
);

/** Vrai tant qu'au moins une pièce jointe n'est pas téléversée. */
const uploadsPending = computed(() =>
  attachments.value.some((a) => a.status !== "done"),
);

function fileExt(name: string): string {
  const i = name.lastIndexOf(".");
  return i > 0 ? name.slice(i + 1).toUpperCase() : "FICHIER";
}

function isImage(type: string): boolean {
  return type.startsWith("image/");
}

async function uploadAttachment(att: PendingAttachment) {
  if (!mail.client) return;
  att.status = "uploading";
  att.progress = 0;
  att.error = "";
  att.controller = new AbortController();
  try {
    const blob = await mail.client.uploadBlob(att.file, {
      signal: att.controller.signal,
      onProgress: (p) => (att.progress = p),
    });
    att.blobId = blob.blobId;
    att.type = blob.type || att.type;
    att.status = "done";
    att.progress = 100;
  } catch (e) {
    if (att.controller.signal.aborted) {
      // Retirée de la liste par cancelUpload — rien à faire.
      return;
    }
    att.status = "error";
    att.error = uploadErrorMessage(e);
  } finally {
    att.controller = null;
  }
}

function onFiles(e: Event) {
  const input = e.target as HTMLInputElement;
  const selected = input.files ? [...input.files] : [];
  input.value = "";
  for (const file of selected) {
    if (mail.client && file.size > mail.client.maxUploadBytes) {
      attachments.value.push({
        id: nextId++,
        file,
        name: file.name,
        size: file.size,
        type: file.type || "application/octet-stream",
        ext: fileExt(file.name),
        status: "error",
        progress: 0,
        blobId: "",
        error: `Fichier trop volumineux — limite : ${maxUploadMB.value} Mo par fichier.`,
        controller: null,
      });
      continue;
    }
    const att: PendingAttachment = {
      id: nextId++,
      file,
      name: file.name,
      size: file.size,
      type: file.type || "application/octet-stream",
      ext: fileExt(file.name),
      status: "uploading",
      progress: 0,
      blobId: "",
      error: "",
      controller: null,
    };
    attachments.value.push(att);
    void uploadAttachment(att);
  }
}

function removeAttachment(att: PendingAttachment) {
  att.controller?.abort();
  attachments.value = attachments.value.filter((a) => a.id !== att.id);
}

function retryAttachment(att: PendingAttachment) {
  void uploadAttachment(att);
}

function splitAddresses(value: string): string[] {
  return value
    .split(/[,\s;]+/)
    .map((s) => s.trim())
    .filter(Boolean);
}

async function send() {
  if (!mail.client || uploadsPending.value) return;
  error.value = "";
  sending.value = true;
  try {
    await mail.client.sendEmail({
      from: mail.address,
      to: splitAddresses(to.value),
      cc: splitAddresses(cc.value),
      subject: subject.value,
      text: text.value,
      attachments: attachments.value.length
        ? attachments.value.map((a) => ({
            blobId: a.blobId,
            name: a.name,
            type: a.type,
            size: a.size,
          }))
        : undefined,
      draftsMailboxId: mail.drafts?.id,
      sentMailboxId: mail.sent?.id,
    });
    emit("sent");
    emit("close");
  } catch (e) {
    error.value = uploadErrorMessage(e);
  } finally {
    sending.value = false;
  }
}

function onClose() {
  for (const a of attachments.value) a.controller?.abort();
  emit("close");
}

onBeforeUnmount(() => {
  for (const a of attachments.value) a.controller?.abort();
});
</script>

<template>
  <div
    class="animate-fade-in fixed inset-0 z-50 overflow-y-auto bg-black/50 p-0 backdrop-blur-sm sm:p-4"
    @click.self="onClose"
  >
    <div class="flex min-h-full items-stretch justify-center sm:items-center">
    <div class="animate-scale-in flex h-full w-full flex-col overflow-hidden bg-white/95 dark:bg-gray-900/95 sm:h-[92vh] sm:max-w-2xl sm:rounded-2xl sm:border sm:border-white/50 sm:shadow-2xl sm:backdrop-blur-2xl dark:sm:border-white/10">
      <div class="flex shrink-0 items-center justify-between border-b border-gray-200 px-4 py-3 dark:border-gray-800 sm:px-5">
        <h3 class="font-semibold">Nouveau message</h3>
        <button class="text-gray-400 transition hover:text-gray-600" @click="onClose"><X class="h-5 w-5" /></button>
      </div>

      <div class="flex flex-1 flex-col gap-3 overflow-y-auto p-4 sm:p-5">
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
            class="input flex-1 py-1.5"
          />
        </div>
        <div class="flex items-center gap-2">
          <label class="w-14 text-sm text-gray-500" for="cc">Cc</label>
          <input
            id="cc"
            v-model="cc"
            class="input flex-1 py-1.5"
          />
        </div>
        <div class="flex items-center gap-2">
          <label class="w-14 text-sm text-gray-500" for="subject">Objet</label>
          <input
            id="subject"
            v-model="subject"
            class="input flex-1 py-1.5"
          />
        </div>
        <textarea
          v-model="text"
          class="input w-full flex-1 resize-none"
          style="min-height: 12rem"
          placeholder="Votre message…"
        />

        <!-- Pièces jointes -->
        <div class="space-y-2">
          <div class="flex items-center gap-3">
            <label class="flex cursor-pointer items-center gap-2 text-sm text-gray-500 hover:text-gray-700">
              <Paperclip class="h-4 w-4" /> Joindre
              <input type="file" multiple class="hidden" @change="onFiles" />
            </label>
            <span class="text-xs text-gray-400">Limite : {{ maxUploadMB }} Mo par fichier</span>
          </div>

          <ul v-if="attachments.length" class="space-y-2">
            <li
              v-for="att in attachments"
              :key="att.id"
              class="rounded-xl border px-3 py-2 text-sm transition"
              :class="att.status === 'error'
                ? 'border-red-200 bg-red-50/60 dark:border-red-500/30 dark:bg-red-500/5'
                : 'border-gray-200 bg-white/60 dark:border-gray-700 dark:bg-gray-800/50'"
            >
              <div class="flex items-center gap-3">
                <component
                  :is="isImage(att.type) ? ImageIcon : FileText"
                  class="h-5 w-5 shrink-0"
                  :class="att.status === 'error' ? 'text-red-400' : 'text-brand-500'"
                />
                <div class="min-w-0 flex-1">
                  <p class="truncate font-medium" :title="att.name">{{ att.name }}</p>
                  <p class="text-xs text-gray-400">
                    {{ att.ext }} · {{ formatSize(att.size) }}
                    <span v-if="att.status === 'uploading'" class="text-brand-600 dark:text-brand-400">
                      — envoi {{ att.progress }} %
                    </span>
                    <span v-else-if="att.status === 'done'" class="text-green-600 dark:text-green-400">— prêt</span>
                  </p>
                  <p v-if="att.error" class="mt-0.5 text-xs text-red-600 dark:text-red-400">{{ att.error }}</p>
                  <div v-if="att.status === 'uploading'" class="mt-1 h-1 overflow-hidden rounded-full bg-gray-200 dark:bg-gray-700">
                    <div
                      class="h-full rounded-full bg-gradient-to-r from-brand-500 to-brand-700 transition-all"
                      :style="{ width: `${att.progress}%` }"
                    />
                  </div>
                </div>
                <button
                  v-if="att.status === 'uploading'"
                  class="rounded-lg p-1.5 text-gray-400 transition hover:bg-gray-100 hover:text-gray-600 dark:hover:bg-gray-700"
                  title="Annuler l'envoi"
                  @click="removeAttachment(att)"
                >
                  <X class="h-4 w-4" />
                </button>
                <button
                  v-else-if="att.status === 'error'"
                  class="rounded-lg p-1.5 text-gray-400 transition hover:bg-gray-100 hover:text-gray-600 dark:hover:bg-gray-700"
                  title="Réessayer"
                  @click="retryAttachment(att)"
                >
                  <RotateCcw class="h-4 w-4" />
                </button>
                <button
                  v-else
                  class="rounded-lg p-1.5 text-gray-400 transition hover:bg-red-50 hover:text-red-600 dark:hover:bg-red-600/10"
                  title="Retirer la pièce jointe"
                  @click="removeAttachment(att)"
                >
                  <X class="h-4 w-4" />
                </button>
              </div>
            </li>
          </ul>
        </div>

        <p v-if="error" class="text-sm text-red-600">{{ error }}</p>
      </div>

      <div class="flex shrink-0 items-center justify-end gap-2 border-t border-gray-200 px-4 py-3 dark:border-gray-800 sm:px-5">
        <span v-if="uploadsPending" class="mr-auto flex items-center gap-1.5 text-xs text-gray-400">
          <Loader2 class="h-3.5 w-3.5 animate-spin" /> Envoi des pièces jointes…
        </span>
        <button class="btn-ghost px-4 py-2 text-sm" @click="onClose">Annuler</button>
        <button
          class="btn-primary flex items-center gap-2 px-5 py-2 text-sm disabled:opacity-50"
          :disabled="sending || uploadsPending || !to.trim()"
          @click="send"
        >
          <Loader2 v-if="sending" class="h-4 w-4 animate-spin" />
          {{ sending ? "Envoi…" : "Envoyer" }}
        </button>
      </div>
    </div>
    </div>
  </div>
</template>
