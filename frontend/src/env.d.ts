/// <reference types="vite/client" />

interface ImportMetaEnv {
  readonly VITE_API_BASE_URL: string;
  readonly VITE_JMAP_BASE_URL: string;
}

interface ImportMeta {
  readonly env: ImportMetaEnv;
}
