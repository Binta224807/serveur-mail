<script setup lang="ts">
import {
  ArrowRight,
  Globe,
  Lock,
  Mail,
  MailOpen,
  ShieldCheck,
  Sparkles,
  UserPlus,
} from "@lucide/vue";
import { useRouter } from "vue-router";

const router = useRouter();

const features = [
  {
    icon: MailOpen,
    title: "Webmail moderne",
    text: "Une interface soignee, rapide et accessible depuis tous vos appareils.",
  },
  {
    icon: ShieldCheck,
    title: "Securite renforcee",
    text: "Chiffrement TLS, authentification forte et hebergement de vos donnees.",
  },
  {
    icon: Globe,
    title: "Domaines personnalises",
    text: "Votre nom de domaine, vos adresses professionnelles @votre-domaine.",
  },
];
</script>

<template>
  <div class="relative flex min-h-screen flex-col overflow-hidden bg-surface-50">
    <!-- Halos décoratifs (même univers que la page de connexion) -->
    <div class="pointer-events-none absolute inset-0 overflow-hidden">
      <div
        class="animate-drift absolute -top-48 left-1/4 h-[30rem] w-[30rem] rounded-full bg-brand-400/25 blur-[110px]"
      />
      <div
        class="animate-drift absolute -bottom-40 right-1/4 h-96 w-96 rounded-full bg-violet-400/15 blur-[110px]"
        style="animation-delay: -6s"
      />
      <div
        class="absolute inset-0 opacity-[0.35] [background-image:linear-gradient(rgb(59_130_246/0.05)_1px,transparent_1px),linear-gradient(90deg,rgb(59_130_246/0.05)_1px,transparent_1px)] [background-size:44px_44px]"
      />
    </div>

    <!-- Barre de navigation -->
    <header class="relative z-10 mx-auto flex w-full max-w-6xl items-center justify-between px-6 py-5">
      <div class="flex items-center gap-3">
        <div
          class="flex h-10 w-10 items-center justify-center rounded-2xl bg-gradient-to-br from-brand-400 to-brand-600 shadow-glow ring-1 ring-white/40"
        >
          <Mail class="h-5 w-5 text-white" />
        </div>
        <span class="text-lg font-bold tracking-tight text-slate-900">Mail-ande</span>
      </div>
      <nav class="flex items-center gap-2">
        <button class="btn-ghost px-4 py-2 text-sm" @click="router.push({ name: 'login' })">
          <Lock class="h-4 w-4" /> Connexion
        </button>
        <button class="btn-primary px-4 py-2 text-sm" @click="router.push({ name: 'register' })">
          <UserPlus class="h-4 w-4" /> Créer un compte
        </button>
      </nav>
    </header>

    <!-- Héro -->
    <main class="relative z-10 mx-auto flex w-full max-w-6xl flex-1 flex-col items-center justify-center px-6 pb-20 pt-10 text-center">
      <div class="animate-fade-up mb-6 inline-flex items-center gap-2 rounded-full border border-brand-200 bg-white/70 px-4 py-1.5 text-xs font-semibold text-brand-700 shadow-soft backdrop-blur-xl dark:border-brand-500/30 dark:bg-gray-900/60 dark:text-brand-300">
        <Sparkles class="h-3.5 w-3.5" />
        Messagerie professionnelle auto-hebergee
      </div>

      <h1
        class="animate-fade-up max-w-3xl text-4xl font-bold leading-tight tracking-tight text-slate-900 sm:text-5xl lg:text-6xl dark:text-white"
        style="animation-delay: 80ms"
      >
        Votre messagerie,
        <span class="bg-gradient-to-r from-brand-500 via-brand-600 to-violet-500 bg-clip-text text-transparent">
          vos regles
        </span>
      </h1>

      <p
        class="animate-fade-up mt-6 max-w-xl text-base leading-relaxed text-slate-500 sm:text-lg dark:text-gray-400"
        style="animation-delay: 160ms"
      >
        Boites mail professionnelles sur votre propre domaine, webmail rapide
        et administration centralisee. Simple, securise, a vous.
      </p>

      <div
        class="animate-fade-up mt-10 flex flex-col items-center gap-3 sm:flex-row"
        style="animation-delay: 240ms"
      >
        <button
          class="btn-primary group px-7 py-3.5 text-base"
          @click="router.push({ name: 'login' })"
        >
          <Lock class="h-4 w-4" /> Se connecter
          <ArrowRight class="h-4 w-4 transition-transform group-hover:translate-x-0.5" />
        </button>
        <button
          class="btn-secondary group px-7 py-3.5 text-base"
          @click="router.push({ name: 'register' })"
        >
          <UserPlus class="h-4 w-4" /> Creer un compte
        </button>
        <button
          class="px-4 py-3.5 text-sm font-medium text-brand-600 transition hover:text-brand-700 dark:text-brand-400"
          @click="router.push({ name: 'webmail' })"
        >
          Acceder au webmail →
        </button>
      </div>

      <!-- Fonctionnalités -->
      <div class="mt-20 grid w-full max-w-4xl gap-4 sm:grid-cols-3">
        <div
          v-for="(f, i) in features"
          :key="f.title"
          class="animate-scale-in rounded-3xl border border-white/70 bg-white/60 p-6 text-left shadow-soft backdrop-blur-xl dark:border-white/10 dark:bg-gray-900/50"
          :style="{ animationDelay: `${300 + i * 100}ms` }"
        >
          <div
            class="mb-4 flex h-11 w-11 items-center justify-center rounded-2xl bg-gradient-to-br from-brand-500 to-brand-700 text-white shadow-glow"
          >
            <component :is="f.icon" class="h-5 w-5" />
          </div>
          <h3 class="font-semibold text-slate-900 dark:text-white">{{ f.title }}</h3>
          <p class="mt-1.5 text-sm leading-relaxed text-slate-500 dark:text-gray-400">{{ f.text }}</p>
        </div>
      </div>
    </main>

    <footer class="relative z-10 pb-6 text-center text-xs text-slate-400">
      Mail-ande — hebergement de messagerie professionnel
    </footer>
  </div>
</template>
