<script setup lang="ts">
import { Check, Copy, Dices, Eye, EyeOff } from "@lucide/vue";
import { computed, ref } from "vue";

import {
  generatePassword,
  PASSWORD_MIN_LENGTH,
  passwordStrength,
} from "@/utils/password";

const props = withDefaults(
  defineProps<{
    modelValue: string;
    placeholder?: string;
    autocomplete?: string;
    required?: boolean;
    /** Affiche la génération auto au montage (comptes créés par un admin). */
    autoGenerate?: boolean;
    /** Affiche la jauge de robustesse sous le champ. */
    showStrength?: boolean;
  }>(),
  {
    placeholder: "",
    autocomplete: "new-password",
    required: false,
    showStrength: true,
  },
);

const emit = defineEmits<{ "update:modelValue": [value: string] }>();

const visible = ref(false);
const copied = ref(false);

const value = computed({
  get: () => props.modelValue,
  set: (v: string) => emit("update:modelValue", v),
});

const strength = computed(() => passwordStrength(props.modelValue));

const strengthColor = computed(() =>
  ["", "bg-red-400", "bg-amber-400", "bg-brand-500", "bg-green-500"][
    strength.value.score
  ],
);

function generate() {
  value.value = generatePassword();
}

async function copy() {
  try {
    await navigator.clipboard.writeText(props.modelValue);
    copied.value = true;
    setTimeout(() => (copied.value = false), 1500);
  } catch {
    // Presse-papiers indisponible (contexte non sécurisé…) : on sélectionne.
    const el = document.activeElement as HTMLInputElement | null;
    el?.select();
  }
}

if (props.autoGenerate && !props.modelValue) generate();
</script>

<template>
  <div>
    <div class="relative">
      <input
        v-model="value"
        :type="visible ? 'text' : 'password'"
        :placeholder="placeholder || `Mot de passe (${PASSWORD_MIN_LENGTH} caractères min.)`"
        :autocomplete="autocomplete"
        :required="required"
        :minlength="PASSWORD_MIN_LENGTH"
        class="input w-full pr-24"
      />
      <div class="absolute inset-y-0 right-1 flex items-center gap-0.5">
        <button
          type="button"
          class="rounded-md p-1.5 text-gray-400 transition hover:bg-gray-100 hover:text-gray-600 dark:hover:bg-gray-700"
          :title="visible ? 'Masquer' : 'Afficher'"
          @click="visible = !visible"
        >
          <EyeOff v-if="visible" class="h-4 w-4" />
          <Eye v-else class="h-4 w-4" />
        </button>
        <button
          type="button"
          class="rounded-md p-1.5 text-gray-400 transition hover:bg-gray-100 hover:text-gray-600 dark:hover:bg-gray-700"
          title="Copier"
          :disabled="!modelValue"
          @click="copy"
        >
          <Check v-if="copied" class="h-4 w-4 text-green-500" />
          <Copy v-else class="h-4 w-4" />
        </button>
        <button
          type="button"
          class="rounded-md p-1.5 text-gray-400 transition hover:bg-gray-100 hover:text-gray-600 dark:hover:bg-gray-700"
          title="Générer un mot de passe sécurisé"
          @click="generate"
        >
          <Dices class="h-4 w-4" />
        </button>
      </div>
    </div>
    <div v-if="modelValue && showStrength" class="mt-1.5 flex items-center gap-2">
      <div class="h-1 flex-1 overflow-hidden rounded-full bg-gray-200 dark:bg-gray-700">
        <div
          class="h-full rounded-full transition-all"
          :class="strengthColor"
          :style="{ width: `${(strength.score / 4) * 100}%` }"
        />
      </div>
      <span class="text-xs" :class="strength.score >= 3 ? 'text-green-600' : 'text-gray-400'">
        {{ strength.label }}
      </span>
    </div>
  </div>
</template>
