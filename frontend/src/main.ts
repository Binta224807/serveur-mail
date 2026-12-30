import { QueryClient, VueQueryPlugin } from "@tanstack/vue-query";
import { createPinia } from "pinia";
import { createApp } from "vue";

import App from "./App.vue";
import router from "./router";
import "./style.css";

/**
 * Détection de bundle obsolète : si le index.html servi par le serveur
 * annonce un hash de bundle différent de celui qui tourne (cache
 * navigateur d'avant un déploiement), on recharge une seule fois.
 * Le marqueur sessionStorage rend la boucle impossible.
 */
async function ensureFreshBundle() {
  try {
    const ctrl = new AbortController();
    const timer = setTimeout(() => ctrl.abort(), 3000);
    const res = await fetch(`/?_=${Date.now()}`, {
      cache: "no-store",
      signal: ctrl.signal,
    });
    clearTimeout(timer);
    const html = await res.text();
    const served = html.match(/assets\/index-([A-Za-z0-9_-]+)\.js/);
    const running = import.meta.url.match(/index-([A-Za-z0-9_-]+)\.js/);
    if (served && running && served[1] !== running[1]) {
      const marker = `bundle-reload:${served[1]}`;
      if (sessionStorage.getItem("bundle-check") !== marker) {
        sessionStorage.setItem("bundle-check", marker);
        window.location.reload();
        // Ne jamais monter l'ancienne version : on attend le reload.
        return false;
      }
    }
  } catch {
    // Hors-ligne ou serveur injoignable : on démarre quand même.
  }
  return true;
}

const app = createApp(App);

app.use(createPinia());
app.use(router);
app.use(VueQueryPlugin, {
  queryClient: new QueryClient({
    defaultOptions: { queries: { retry: 1, staleTime: 15_000 } },
  }),
});

async function boot() {
  const fresh = await ensureFreshBundle();
  if (!fresh) return; // rechargement en cours : ne pas monter l'ancienne version
  app.mount("#app");
}

void boot();
