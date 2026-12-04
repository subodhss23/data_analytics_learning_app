# Security — Query & Frame

**Version:** 0.1  
**Scope:** Prototype, production beta, and Podman deployment  
**Security owner:** Engineering lead  
**Review cadence:** Before beta, before public launch, and after any material architecture change

---

## 1. Security principles

1. **Untrusted by default.** Learner code, readout text, uploaded files, and third-party responses are untrusted.
2. **Least privilege.** The web tier cannot write directly to the database without the API. Executors cannot reach the network or the application database.
3. **No secrets in the client.** The browser receives only public configuration.
4. **Fail closed.** Auth, entitlement, and grading decisions fail closed, not open.
5. **Separate identity from content.** Learner PII never enters the teaching datasets.
6. **Make the boundary legible.** Document what the prototype does not protect, and what production adds.

---

## 2. Assets

| Asset | Sensitivity | Notes |
|---|---|---|
| User identity (email, Google subject, name) | High | PII |
| Session cookies and OAuth tokens | Critical | Never log |
| Learner code and readouts | Medium | May contain employer context |
| Progress and evidence | Medium | Learning record |
| Billing records | High | Legal retention |
| Teaching datasets | Low | Synthetic |
| Expected answers and hidden tests | High | IP / assessment integrity |
| API keys, DB credentials, signing keys | Critical | Secret manager only |
| Audit logs | High | Security and compliance |

---

## 3. Trust boundaries

```text
Browser (untrusted)
  │  HTTPS
  ▼
Reverse proxy / TLS (trusted)
  │
  ├── Static web (trusted, read-only)
  │
  ▼
API (trusted, authenticated)
  ├── PostgreSQL (private network)
  ├── Redis (private network)
  ├── Object storage (private)
  └── Grading queue
        │
        ▼
   Sandboxed executor (untrusted code)
        │  no network, read-only dataset mount, hard limits
        ▼
   Disposable result
```

The browser is never trusted for:
- Entitlements.
- Public certificates.
- Paid assessment results.
- Admin actions.

---

## 4. Authentication and sessions

### Prototype

- Local profile, theme, progress, and bounded result snapshots in `localStorage`.
- Downloaded HTML artifacts contain learner code and readouts; treat them as user-controlled files, not trusted uploads.
- No real authentication.
- No sensitive data.
- The prototype explicitly states that it is not a secure multi-tenant service.

### Production

- **Google OIDC** with authorization code + PKCE.
- Validate `state`, `nonce`, `iss`, `aud`, `exp`, and the ID token signature.
- Create a server-side session after a successful callback.
- Session cookie: `HttpOnly`, `Secure`, `SameSite=Lax`, `__Host-` prefix where possible.
- Session rotation on login and privilege change.
- CSRF protection on state-changing requests (double-submit token or same-site + origin check).
- Rate limits on auth initiation and callback.
- Logout revokes the session server-side.
- Account deletion revokes all sessions.

### Authorization

- Every API request resolves the user from the session, not from a client-supplied user ID.
- Row-level security in PostgreSQL uses `app.user_id` set inside the transaction.
- Admin and editor roles are checked server-side, never by hiding UI.
- Entitlements are resolved server-side from the subscription table.
- Public portfolio pages use a dedicated read-only view with visibility checks.
- `GET /v1/problems/:slug/dual-proof` returns only the authenticated learner's own attempts for that problem. It must verify ownership of both route attempts, not just the problem ID.
- Dual proof never returns hidden expected values or model solutions; it returns the learner's saved code, readout, and verification state.
- Portfolio artifacts are generated from the learner's own bounded result and code. All learner text is HTML-escaped; the artifact has no external assets and no hidden expected values.

---

## 5. Code execution

### Prototype

- SQL runs in DuckDB-WASM in the browser.
- Python runs in Pyodide in a web worker.
- The SQL guard rejects multiple statements and forbidden keywords.
- The guard is a UX measure, not a security boundary. A determined user can bypass it.
- The prototype does not process sensitive data and does not issue paid credentials.

### Production

Server-authoritative execution is required for paid or public proof.

**SQL sandbox**

- Read-only database role.
- Per-dataset schema or attached read-only DuckDB file.
- `statement_timeout`, `idle_in_transaction_session_timeout`.
- Row limit and maximum result size.
- No `COPY`, `ATTACH`, `INSTALL`, `LOAD`, `CREATE`, `ALTER`, `DROP`, `TRUNCATE`, `GRANT`, or `REVOKE`.
- Separate connection per request; no shared session state.
- No access to application tables (users, billing, answers).

**Python sandbox**

- Disposable container with a non-root user.
- No network namespace (`--network=none`).
- Read-only root filesystem; `tmpfs` for `/tmp`.
- Read-only dataset mount.
- CPU, memory, process, file-size, and wall-clock limits.
- Seccomp profile; no `ptrace`, no kernel module access.
- No access to Docker/Podman socket, cloud metadata, or host filesystem.
- Kill and recreate after every run or on timeout.
- Capture stdout/stderr with size limits.

**Considered options:** gVisor, nsjail, Firecracker, Kata Containers. Choose the simplest isolation that passes the threat model and can be operated by a small team. Do not rely on `chroot` or a Python-level sandbox alone.

**Result integrity**

- Hidden fixtures and randomized variants.
- Server-issued nonce per attempt.
- Compare server-side; do not trust a client-submitted pass flag.
- Rate-limit attempts.
- Log suspicious patterns.

---

## 6. Application security

### Input validation

- JSON schema validation on every API request.
- Maximum request body size.
- Maximum code length (e.g., 20KB).
- Maximum readout length (e.g., 8KB).
- Reject unknown fields where appropriate.
- Normalize Unicode and trim text.

### Output encoding

- React escapes text by default.
- Do not use `dangerouslySetInnerHTML` with learner content.
- The only `dangerouslySetInnerHTML` in the app is syntax highlighting of known code with escaped tokens.
- The theme bootstrap is an external `/theme-init.js` file, not an inline script, so it remains compatible with a strict `script-src 'self'` policy.
- Markdown rendering does not allow raw HTML.

### Headers

```text
Content-Security-Policy:
  default-src 'self';
  script-src 'self' 'wasm-unsafe-eval';
  style-src 'self' 'unsafe-inline' https://fonts.googleapis.com;
  font-src 'self' https://fonts.gstatic.com;
  img-src 'self' data:;
  connect-src 'self' https://cdn.jsdelivr.net;
  worker-src 'self' blob:;
  frame-ancestors 'none';
  base-uri 'self';
  form-action 'self';
Strict-Transport-Security: max-age=63072000; includeSubDomains; preload
X-Content-Type-Options: nosniff
Referrer-Policy: strict-origin-when-cross-origin
Permissions-Policy: camera=(), microphone=(), geolocation=()
Cross-Origin-Opener-Policy: same-origin
Cross-Origin-Embedder-Policy: require-corp (only if required by WASM threads)
```

**Note:** Pyodide and DuckDB-WASM may require `wasm-unsafe-eval`, `worker-src blob:`, and careful COOP/COEP. Test the actual production CSP; do not copy a generic policy.

### Dependencies

- Lockfile committed.
- CI dependency audit; no high/critical without a documented exception.
- Pin container images by digest.
- Review new dependencies for size, maintenance, and license.
- Avoid packages that execute install scripts unless approved.

### File uploads (later)

- If project artifacts or datasets are uploaded: virus scan, MIME sniffing, size limits, image re-encoding, no SVG, private object storage, signed URLs.
- Do not serve user uploads from the app origin.

---

## 7. Data protection and privacy

- Teaching data is synthetic.
- Production learner data is limited to identity, progress, attempts, readouts, projects, and billing.
- Do not collect government IDs, precise location, health data, or payment card data.
- Payment card data is handled by the billing provider; never store it.
- Encrypt data in transit (TLS 1.2+) and at rest (volume encryption + encrypted backups).
- Pseudonymize analytics user IDs after 90 days.
- Do not log code, readouts, emails, tokens, or cookies.
- Redact PII from error reports.
- Provide export and deletion.
- Document subprocessors (Google, billing, email, AI, hosting).
- Honor GDPR/CCPA requests within the required window.
- Data residency: document where production data lives.

### Retention

| Data | Retention |
|---|---|
| Profile | Until deletion |
| Attempts | 24 months |
| Readouts | Until deletion |
| Analytics | 24 months, pseudonymized |
| Audit | 24 months |
| Billing | 7 years |
| Backups | 35 days |

---

## 8. Infrastructure security (Podman / AlmaLinux)

- Rootless Podman; dedicated service user.
- systemd Quadlet units with resource limits.
- SELinux enforcing; volumes labeled `:Z`.
- No published database or Redis ports.
- Internal Podman network for app services.
- Read-only root filesystem for web and API where possible.
- `--cap-drop=ALL`, add only required capabilities.
- `no-new-privileges`.
- Secrets via Podman secrets or systemd `EnvironmentFile` with `0600`.
- TLS termination at Caddy/nginx; HSTS.
- Firewall: only 80/443 exposed; SSH restricted.
- Automatic security updates; reboot window.
- Fail2ban or equivalent for SSH and auth endpoints.
- Separate database volume; encrypted backups to off-host object storage.
- Restore test monthly.
- Logs to journald; ship to a central store; retention.
- Monitor CVEs for the base image and Podman.

### Container checklist

- [ ] Non-root user.
- [ ] Pinned base image digest.
- [ ] Multi-stage build; no build tools in runtime.
- [ ] Read-only root filesystem.
- [ ] `tmpfs` for writable temp.
- [ ] No secrets in image layers.
- [ ] Health check.
- [ ] Resource limits.
- [ ] Logging to stdout/stderr.
- [ ] Graceful shutdown.

---

## 9. Threat model (STRIDE)

| Threat | Example | Mitigation |
|---|---|---|
| **Spoofing** | Stolen session; fake OAuth callback | PKCE, state/nonce, secure cookies, session rotation |
| **Tampering** | Client edits pass flag; altered progress | Server-authoritative grading; RLS; signed requests |
| **Repudiation** | User denies publishing an artifact | Audit log; timestamps |
| **Information disclosure** | Expected answers leak; PII in logs | Server-side answers; log scrubbing; private buckets |
| **Denial of service** | Infinite loop; expensive query | Timeouts, row limits, rate limits, queue backpressure |
| **Elevation of privilege** | Learner calls admin API | Server-side role checks; no UI-only gates |
| **Sandbox escape** | Python reads host files | gVisor/nsjail; no network; read-only mounts |
| **Supply chain** | Malicious dependency | Lockfile, audit, pinned images, review |
| **Prompt injection** | Learner text tells AI to reveal answers | Treat as data; system prompt; output filters |
| **Data exfiltration** | Code reads env vars | No secrets in executor; no network; minimal env |

---

## 10. Incident response

### Severity

- **SEV-1:** data breach, auth bypass, sandbox escape, production outage.
- **SEV-2:** grading integrity issue, billing error, widespread 5xx.
- **SEV-3:** limited content error, single-user issue.
- **SEV-4:** cosmetic or documentation issue.

### Runbook

1. **Detect** — alert, report, or monitoring.
2. **Contain** — revoke sessions, disable feature flag, isolate container, rotate secrets.
3. **Assess** — scope, data involved, users affected.
4. **Eradicate** — patch, rebuild, redeploy.
5. **Recover** — restore service, verify data integrity.
6. **Notify** — legal/security; users if required; status page.
7. **Learn** — blameless postmortem within 5 business days.

### Contacts

- Security lead: _to be filled before beta._
- Infrastructure: _to be filled._
- Legal/privacy: _to be filled._
- Billing provider: _to be filled._

---

## 11. Security checklist

### Before private beta

- [ ] Threat model reviewed.
- [ ] OAuth PKCE and session hardening complete.
- [ ] CSRF and rate limits on auth and submissions.
- [ ] RLS enabled and tested.
- [ ] SQL sandbox with read-only role and statement timeout.
- [ ] Python sandbox decision made (gVisor/nsjail/Firecracker).
- [ ] No secrets in client bundle.
- [ ] CSP and headers tested.
- [ ] Dependency audit clean.
- [ ] Backups encrypted and restore tested.
- [ ] Audit logging for admin and auth.
- [ ] Privacy policy and deletion flow.
- [ ] Incident contacts and runbook.

### Before public launch

- [ ] External penetration test or independent review.
- [ ] Rate-limit load test.
- [ ] Sandbox escape review.
- [ ] Billing webhook signature verification.
- [ ] Subprocessor list published.
- [ ] Data processing agreement.
- [ ] Status page and on-call.
- [ ] Security headers verified in production.
- [ ] Log redaction verified.
- [ ] Access review for admin accounts.

---

## 12. Known prototype limitations

- Client-side checks are tamperable.
- The SQL keyword guard is not a security boundary.
- Pyodide runs with browser permissions; it is not a hardened multi-tenant sandbox.
- Local profile data is not encrypted at rest beyond browser storage.
- No real authentication or authorization.
- No audit trail.
- No rate limiting.
- No production CSP or TLS in the local prototype.

These are acceptable only because the prototype uses synthetic data and issues no paid credentials. Production must close them.
