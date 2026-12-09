/**
 * Zero-dependency ESM client for the MailCheck disposable-email API.
 * Docs: https://mailcheck.moersbergerit.de/api.html
 */

export const DEFAULT_BASE_URL = "https://mailcheck.moersbergerit.de";

export class MailCheckError extends Error {
  constructor(message, statusCode = null, payload = null) {
    super(message);
    this.name = "MailCheckError";
    this.statusCode = statusCode;
    this.payload = payload;
  }
}

export class MailCheckClient {
  constructor({ apiKey = null, baseUrl = DEFAULT_BASE_URL, fetchImpl = globalThis.fetch } = {}) {
    this.apiKey = apiKey;
    this.baseUrl = baseUrl.replace(/\/+$/, "");
    this.fetchImpl = fetchImpl;
  }

  async _request(method, path, payload = null) {
    const headers = { Accept: "application/json" };
    if (this.apiKey) headers["X-API-Key"] = this.apiKey;
    const init = { method, headers };
    if (payload !== null) {
      headers["Content-Type"] = "application/json";
      init.body = JSON.stringify(payload);
    }
    const res = await this.fetchImpl(`${this.baseUrl}${path}`, init);
    const data = await res.json().catch(() => null);
    if (!res.ok) {
      throw new MailCheckError(`MailCheck API error (HTTP ${res.status})`, res.status, data);
    }
    return data;
  }

  async checkEmail(email) {
    if (!email || typeof email !== "string") {
      throw new Error("email must be a non-empty string");
    }
    return this._request("POST", "/api/v1/pruefen", { email: email.trim() });
  }

  async checkBatch(emails) {
    if (!Array.isArray(emails) || emails.length === 0) {
      throw new Error("emails must be a non-empty array");
    }
    return this._request("POST", "/api/v1/pruefen/stapel", {
      emails: emails.map((e) => String(e).trim()),
    });
  }

  async checkDomains(domains) {
    if (!Array.isArray(domains) || domains.length === 0) {
      throw new Error("domains must be a non-empty array");
    }
    return this._request("POST", "/api/v1/domains/pruefen", {
      domains: domains.map((d) => String(d).trim().toLowerCase()),
    });
  }

  async status() {
    return this._request("GET", "/api/v1/stand");
  }

  async shouldBlock(email, { blockAliases = false } = {}) {
    const res = await this.checkEmail(email);
    if (res?.empfehlung === "ablehnen") return true;
    if (blockAliases && res?.ergebnis === "alias") return true;
    return false;
  }
}
