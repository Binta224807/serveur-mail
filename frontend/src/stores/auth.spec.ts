import { createPinia, setActivePinia } from "pinia";
import { beforeEach, describe, expect, it, vi } from "vitest";

vi.mock("axios", () => ({
  default: {
    post: vi.fn(),
  },
}));

import axios from "axios";

import { useAuthStore } from "./auth";

const post = axios.post as ReturnType<typeof vi.fn>;

describe("auth store", () => {
  beforeEach(() => {
    localStorage.clear();
    setActivePinia(createPinia());
    vi.clearAllMocks();
  });

  it("login stocke les jetons et l'utilisateur", async () => {
    post.mockResolvedValueOnce({
      data: {
        access: "acc",
        refresh: "ref",
        user: { id: 1, email: "a@b.test", username: "a", role: "admin" },
      },
    });
    const auth = useAuthStore();
    await auth.login("a@b.test", "pw");

    expect(auth.accessToken).toBe("acc");
    expect(auth.isAuthenticated).toBe(true);
    expect(auth.isAdmin).toBe(true);
    expect(localStorage.getItem("access")).toBe("acc");
  });

  it("logout purge l'état et le stockage", () => {
    const auth = useAuthStore();
    auth.accessToken = "x";
    auth.logout();

    expect(auth.isAuthenticated).toBe(false);
    expect(localStorage.getItem("access")).toBeNull();
  });
});
