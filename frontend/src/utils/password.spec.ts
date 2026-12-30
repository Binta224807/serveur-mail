import { describe, expect, it } from "vitest";

import { formatSize } from "@/utils/format";
import {
  generatePassword,
  PASSWORD_MIN_LENGTH,
  passwordStrength,
} from "@/utils/password";

describe("generatePassword", () => {
  it("génère un mot de passe conforme à la politique (12+ caractères)", () => {
    for (let i = 0; i < 50; i++) {
      const pw = generatePassword();
      expect(pw.length).toBeGreaterThanOrEqual(PASSWORD_MIN_LENGTH);
    }
  });

  it("contient les 4 classes de caractères", () => {
    for (let i = 0; i < 20; i++) {
      const pw = generatePassword();
      expect(pw).toMatch(/[a-z]/);
      expect(pw).toMatch(/[A-Z]/);
      expect(pw).toMatch(/\d/);
      expect(pw).toMatch(/[^a-zA-Z0-9]/);
    }
  });

  it("produit des valeurs différentes à chaque appel", () => {
    const set = new Set(Array.from({ length: 20 }, () => generatePassword()));
    expect(set.size).toBe(20);
  });

  it("respecte une longueur demandée supérieure", () => {
    expect(generatePassword(32)).toHaveLength(32);
  });
});

describe("passwordStrength", () => {
  it("note un mot de passe vide à 0", () => {
    expect(passwordStrength("").score).toBe(0);
  });

  it("note faible un mot de passe court et simple", () => {
    expect(passwordStrength("abc").score).toBeLessThanOrEqual(2);
  });

  it("note très fort un mot de passe long et diversifié", () => {
    const s = passwordStrength("Xk9#mQ2$vLp8!nR4");
    expect(s.score).toBeGreaterThanOrEqual(3);
  });
});

describe("formatSize", () => {
  it("formate les différentes unités", () => {
    expect(formatSize(500)).toBe("500 o");
    expect(formatSize(2048)).toBe("2.0 Ko");
    expect(formatSize(5 * 1024 * 1024)).toBe("5.0 Mo");
    expect(formatSize(2 * 1024 ** 3)).toBe("2.0 Go");
  });

  it("gère les valeurs invalides", () => {
    expect(formatSize(-1)).toBe("—");
    expect(formatSize(NaN)).toBe("—");
  });
});
