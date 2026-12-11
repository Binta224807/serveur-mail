import axios from "axios";
import { beforeEach, describe, expect, it, vi } from "vitest";

vi.mock("axios", () => ({
  default: {
    create: vi.fn(),
  },
}));

import { JmapClient } from "./jmap";

const create = axios.create as ReturnType<typeof vi.fn>;

function fakeHttp() {
  return { get: vi.fn(), post: vi.fn() };
}

const session = {
  apiUrl: "https://mail.test/jmap/",
  downloadUrl: "https://mail.test/download/{accountId}/{blobId}/{name}",
  uploadUrl: "https://mail.test/upload/{accountId}/",
  capabilities: {},
  accounts: { a1: { name: "alice@example.test", isPersonal: true } },
  primaryAccounts: { "urn:ietf:params:jmap:mail": "a1" },
  username: "alice@example.test",
};

describe("JmapClient", () => {
  beforeEach(() => vi.clearAllMocks());

  it("connect récupère la session et l'accountId primaire mail", async () => {
    const http = fakeHttp();
    create.mockReturnValue(http);
    http.get.mockResolvedValue({ data: session });

    const client = new JmapClient("alice@example.test", "pw");
    await client.connect();

    expect(http.get).toHaveBeenCalledWith("/.well-known/jmap");
    expect(client.accountId).toBe("a1");
    expect(create).toHaveBeenCalledWith(
      expect.objectContaining({
        headers: expect.objectContaining({
          Authorization: `Basic ${btoa("alice@example.test:pw")}`,
        }),
      }),
    );
  });

  it("call envoie l'enveloppe JMAP et retourne le corps de la réponse", async () => {
    const http = fakeHttp();
    create.mockReturnValue(http);
    http.get.mockResolvedValue({ data: session });
    http.post.mockResolvedValue({
      data: { methodResponses: [["Email/query", { ids: ["m1"], total: 1 }, "c1"]] },
    });

    const client = new JmapClient("u", "p");
    await client.connect();
    const res = await client.listEmails("mb1");

    const payload = http.post.mock.calls[0][1];
    expect(payload.using).toContain("urn:ietf:params:jmap:mail");
    expect(payload.methodCalls[0][0]).toBe("Email/query");
    expect(payload.methodCalls[0][1].filter.inMailbox).toBe("mb1");
    expect(res.ids).toEqual(["m1"]);
  });

  it("call lève une erreur sur réponse JMAP 'error'", async () => {
    const http = fakeHttp();
    create.mockReturnValue(http);
    http.get.mockResolvedValue({ data: session });
    http.post.mockResolvedValue({
      data: { methodResponses: [["error", { type: "forbidden" }, "c1"]] },
    });

    const client = new JmapClient("u", "p");
    await client.connect();
    await expect(client.getMailboxes()).rejects.toThrow("forbidden");
  });
});
