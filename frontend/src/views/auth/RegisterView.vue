<script setup lang="ts">
import { ArrowLeft, CheckCircle2, Globe, Mail, UserPlus } from "@lucide/vue";
import { onMounted, ref } from "vue";
import { useRouter } from "vue-router";

import PasswordInput from "@/components/PasswordInput.vue";
import api, { apiError } from "@/services/api";
import { PASSWORD_MIN_LENGTH } from "@/utils/password";

const router = useRouter();

interface PublicDomain {
  id: number;
  name: string;
}

const domains = ref<PublicDomain[]>([]);
const domainsLoaded = ref(false);
const domainId = ref<number | null>(null);
const localPart = ref("");
const password = ref("");
const passwordConfirm = ref("");
const error = ref("");
const loading = ref(false);
const done = ref<{ address: string } | null>(null);

onMounted(async () => {
  try {
    const { data } = await api.get<PublicDomain[]>("/auth/register/domains/");
    domains.value = data;
    if (data.length === 1) domainId.value = data[0].id;
  } catch {
    error.value = "Impossible de charger les domaines disponibles.";
  } finally {
    domainsLoaded.value = true;
  }
});

const selectedDomain = () =>
  domains.value.find((d) => d.id === domainId.value)?.name ?? "";

async function submit() {
  error.value = "";
  if (password.value !== passwordConfirm.value) {
    error.value = "Les deux mots de passe ne correspondent pas.";
    return;
  }
  if (password.value.length < PASSWORD_MIN_LENGTH) {
    error.value = `Mot de passe : ${PASSWORD_MIN_LENGTH} caractères minimum.`;
    return;
  }
  loading.value = true;
  try {
    const { data } = await api.post("/auth/register/", {
      domain: domainId.value,
      local_part: localPart.value.trim().toLowerCase(),
      password: password.value,
      password_confirm: passwordConfirm.value,
    });
    done.value = { address: data.address };
  } catch (e) {
    error.value = apiError(e, "Création du compte impossible.");
  } finally {
    loading.value = false;
  }
}
</script>

<template>
  <div class="flex min-h-screen items-center justify-center overflow-hidden bg-surface-50 px-4 py-10">
    <div class="pointer-events-none absolute inset-0 overflow-hidden">
      <div
        class="animate-drift absolute -top-48 left-1/4 h-[30rem] w-[30rem] rounded-full bg-brand-400/25 blur-[110px]"
      />
      <div
        class="animate-drift absolute -bottom-40 right-1/4 h-96 w-96 rounded-full bg-violet-400/15 blur-[110px]"
        style="animation-delay: -6s"
      />
    </div>

    <div class="animate-scale-in relative w-full max-w-md">
      <button
        class="mb-6 flex items-center gap-1.5 text-sm font-medium text-slate-500 transition hover:text-brand-600"
        @click="router.push({ name: 'home' })"
      >
        <ArrowLeft class="h-4 w-4" /> Retour à l'accueil
      </button>

      <!-- Succès -->
      <div
        v-if="done"
        class="rounded-[2rem] border border-white/80 bg-white/70 p-8 text-center shadow-lift backdrop-blur-2xl"
      >
        <CheckCircle2 class="mx-auto mb-4 h-12 w-12 text-green-500" />
        <h1 class="text-2xl font-bold text-slate-900">Compte créé !</h1>
        <p class="mt-3 text-sm leading-relaxed text-slate-500">
          Votre adresse
          <span class="font-semibold text-brand-600">{{ done.address }}</span>
          est en cours d'activation sur le serveur mail (quelques secondes).
          Vous pourrez ensuite vous connecter au webmail avec cette adresse
          et le mot de passe choisi.
        </p>
        <div class="mt-6 flex flex-col gap-2">
          <button class="btn-primary justify-center py-3" @click="router.push({ name: 'login' })">
            <Mail class="h-4 w-4" /> Se connecter
          </button>
          <button class="btn-ghost justify-center py-2.5 text-sm" @click="router.push({ name: 'webmail' })">
            Aller au webmail
          </button>
        </div>
      </div>

      <!-- Formulaire -->
      <template v-else>
        <div class="mb-8 flex flex-col items-center gap-4">
          <div
            class="flex h-16 w-16 items-center justify-center rounded-3xl bg-gradient-to-br from-brand-400 to-brand-600 shadow-glow ring-4 ring-white/50"
          >
            <UserPlus class="h-8 w-8 text-white" />
          </div>
          <div class="text-center">
            <h1 class="text-2xl font-bold tracking-tight text-slate-900">Créer un compte</h1>
            <p class="mt-1 text-sm font-medium text-slate-500">Votre adresse e-mail professionnelle</p>
          </div>
        </div>

        <form
          class="space-y-5 rounded-[2rem] border border-white/80 bg-white/70 p-8 shadow-lift backdrop-blur-2xl"
          @submit.prevent="submit"
        >
          <div class="space-y-1.5">
            <label class="text-sm font-semibold text-slate-600" for="domain">Domaine</label>
            <div class="relative">
              <Globe class="pointer-events-none absolute left-3.5 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-400" />
              <select
                id="domain"
                v-model="domainId"
                required
                class="input w-full appearance-none py-3 pl-10"
                :disabled="!domainsLoaded"
              >
                <option :value="null" disabled>
                  {{ domainsLoaded ? "Choisir un domaine" : "Chargement…" }}
                </option>
                <option v-for="d in domains" :key="d.id" :value="d.id">@{{ d.name }}</option>
              </select>
            </div>
            <p v-if="domainsLoaded && !domains.length" class="text-xs text-amber-600">
              Aucune adresse publique n'est ouverte pour le moment — contactez
              l'administrateur.
            </p>
          </div>

          <div class="space-y-1.5">
            <label class="text-sm font-semibold text-slate-600" for="local">Adresse e-mail</label>
            <div class="flex items-center gap-0">
              <input
                id="local"
                v-model="localPart"
                required
                pattern="[a-z0-9][a-z0-9_%+.-]*"
                placeholder="votre.nom"
                class="input flex-1 rounded-r-none py-3"
                style="border-top-right-radius: 0; border-bottom-right-radius: 0"
              />
              <span
                class="flex h-[46px] shrink-0 items-center rounded-r-2xl border border-l-0 border-slate-200 bg-slate-50 px-3 text-sm font-medium text-slate-500 dark:border-gray-700 dark:bg-gray-800 dark:text-gray-400"
              >
                @{{ selectedDomain() || "…" }}
              </span>
            </div>
            <p class="text-xs text-slate-400">Lettres minuscules, chiffres, . _ % + -</p>
          </div>

          <div class="space-y-1.5">
            <label class="text-sm font-semibold text-slate-600">Mot de passe</label>
            <PasswordInput v-model="password" />
          </div>

          <div class="space-y-1.5">
            <label class="text-sm font-semibold text-slate-600">Confirmer le mot de passe</label>
            <PasswordInput v-model="passwordConfirm" :show-strength="false" placeholder="Ressaisissez le mot de passe" />
          </div>

          <p v-if="error" class="rounded-2xl bg-red-50 px-4 py-3 text-sm font-medium text-red-600 ring-1 ring-red-100">
            {{ error }}
          </p>

          <button
            type="submit"
            :disabled="loading || !domainId || !localPart.trim()"
            class="btn-primary w-full justify-center py-3 text-base"
          >
            {{ loading ? "Création…" : "Créer mon adresse" }}
          </button>

          <p class="pt-1 text-center text-sm text-slate-500">
            Déjà un compte ?
            <button type="button" class="font-semibold text-brand-600 hover:underline" @click="router.push({ name: 'login' })">
              Se connecter
            </button>
          </p>
        </form>
      </template>
    </div>
  </div>
</template>
