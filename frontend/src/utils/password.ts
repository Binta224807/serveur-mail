/**
 * Génération et évaluation de mots de passe.
 *
 * La politique backend/Django impose : 12 caractères minimum, pas de mot de
 * passe courant, pas entièrement numérique. Stalwart accepte ces mots de
 * passe sans restriction supplémentaire — le générateur produit donc des
 * secrets longs (20 caractères) avec les 4 classes de caractères.
 */

export const PASSWORD_MIN_LENGTH = 12;

const LOWER = "abcdefghjkmnpqrstuvwxyz";
const UPPER = "ABCDEFGHJKMNPQRSTUVWXYZ";
const DIGITS = "23456789";
const SYMBOLS = "!@#$%&*+-=?";
const ALL = LOWER + UPPER + DIGITS + SYMBOLS;

function randomIndex(max: number): number {
  const buf = new Uint32Array(1);
  crypto.getRandomValues(buf);
  return buf[0] % max;
}

/**
 * Génère un mot de passe cryptographiquement sécurisé.
 * Chaque classe (minuscule, majuscule, chiffre, symbole) est garantie,
 * puis le tout est mélangé via le générateur aléatoire du navigateur.
 */
export function generatePassword(length = 20): string {
  const len = Math.max(PASSWORD_MIN_LENGTH, length);
  const chars: string[] = [
    LOWER[randomIndex(LOWER.length)],
    UPPER[randomIndex(UPPER.length)],
    DIGITS[randomIndex(DIGITS.length)],
    SYMBOLS[randomIndex(SYMBOLS.length)],
  ];
  while (chars.length < len) {
    chars.push(ALL[randomIndex(ALL.length)]);
  }
  // Mélange Fisher-Yates avec crypto.getRandomValues
  for (let i = chars.length - 1; i > 0; i--) {
    const j = randomIndex(i + 1);
    [chars[i], chars[j]] = [chars[j], chars[i]];
  }
  return chars.join("");
}

export interface PasswordStrength {
  /** 0 (vide) à 4 (très fort) */
  score: number;
  label: string;
}

/** Évalue la robustesse : longueur + diversité des classes de caractères. */
export function passwordStrength(pw: string): PasswordStrength {
  if (!pw) return { score: 0, label: "" };
  let score = 0;
  if (pw.length >= PASSWORD_MIN_LENGTH) score += 1;
  const classes = [
    /[a-z]/.test(pw),
    /[A-Z]/.test(pw),
    /\d/.test(pw),
    /[^a-zA-Z0-9]/.test(pw),
  ].filter(Boolean).length;
  score += Math.min(classes, 3);
  if (pw.length >= 16) score += 1;
  const clamped = Math.min(score, 4);
  const labels = ["", "Faible", "Moyen", "Fort", "Très fort"];
  return { score: clamped, label: labels[clamped] };
}
