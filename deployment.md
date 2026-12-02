# Deployment Runbook — Query & Frame

**Target:** AlmaLinux 9 / Red Hat Enterprise Linux 9, rootless Podman  
**Topology:** static web + API + worker + PostgreSQL + Redis + object storage + reverse proxy  
**Status:** production design; prototype runs with `pnpm dev` only.

---

## 1. Environments

| Environment | Purpose | Data | Auth | URL |
|---|---|---|---|---|
| Local | Development | Synthetic | None | `http://127.0.0.1:5173` |
| Preview | PR review | Synthetic | None | ephemeral |
| Staging | Release candidate | Synthetic + test accounts | Google test client | `staging.queryandframe.com` |
| Production | Learners | Real learner data + synthetic teaching data | Google OIDC | `app.queryandframe.com` |

Never use production learner data in staging.

---

## 2. Host prerequisites (AlmaLinux 9)

```bash
sudo dnf update -y
sudo dnf install -y podman podman-docker git curl jq firewalld policycoreutils-python-utils
sudo systemctl enable --now podman.socket
sudo systemctl enable --now firewalld
```

Create a dedicated service user:

```bash
sudo useradd --create-home --shell /bin/bash qf
sudo loginctl enable-linger qf
```

Rootless Podman requires subordinate UID/GID ranges. Verify:

```bash
grep qf /etc/subuid /etc/subgid
```

Set firewall:

```bash
sudo firewall-cmd --permanent --add-service=http
sudo firewall-cmd --permanent --add-service=https
sudo firewall-cmd --reload
```

SSH is restricted to key auth and a management network where possible.

---

## 3. Directory layout

```text
/srv/queryandframe/
├── app/                    # release checkout or built assets
├── env/
│   ├── api.env             # 0600
│   └── worker.env          # 0600
├── secrets/
│   ├── db_password
│   ├── session_secret
│   └── google_client_secret
├── data/
│   ├── postgres/
│   ├── redis/
│   └── minio/
├── backups/
└── quadlet/
    ├── qf-web.container
    ├── qf-api.container
    ├── qf-worker.container
    ├── qf-db.container
    ├── qf-redis.container
    ├── qf-minio.container
    └── qf-caddy.container
```

Permissions:

```bash
sudo chown -R qf:qf /srv/queryandframe
chmod 700 /srv/queryandframe/env /srv/queryandframe/secrets
chmod 600 /srv/queryandframe/secrets/*
```

---

## 4. Build images

### 4.1 Web (static React)

`app/Containerfile`

```dockerfile
FROM node:22-alpine AS build
WORKDIR /app
RUN corepack enable
COPY package.json pnpm-lock.yaml ./
RUN pnpm install --frozen-lockfile
COPY . .
RUN pnpm build

FROM nginxinc/nginx-unprivileged:1.27-alpine
COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build /app/dist /usr/share/nginx/html
EXPOSE 8080
```

`app/nginx.conf`

```nginx
server {
  listen 8080;
  server_name _;
  root /usr/share/nginx/html;
  index index.html;

  gzip on;
  gzip_types text/plain text/css application/javascript application/json application/wasm image/svg+xml;
  gzip_min_length 1024;

  location /assets/ {
    add_header Cache-Control "public, max-age=31536000, immutable";
    try_files $uri =404;
  }

  location = /theme-init.js {
    add_header Cache-Control "no-cache";
    try_files $uri =404;
  }

  location /data/ {
    add_header Cache-Control "public, max-age=86400";
    try_files $uri =404;
  }

  location /duckdb/ {
    types { application/wasm wasm; }
    add_header Cache-Control "public, max-age=31536000, immutable";
    try_files $uri =404;
  }

  location / {
    add_header Cache-Control "no-cache";
    try_files $uri $uri/ /index.html;
  }

  add_header X-Content-Type-Options "nosniff" always;
  add_header Referrer-Policy "strict-origin-when-cross-origin" always;
}
```

Build:

```bash
podman build -t localhost/qf-web:0.1.0 -f Containerfile .
```

### 4.2 API

`api/Containerfile`

```dockerfile
FROM python:3.12-slim AS runtime
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1
RUN groupadd --system app && useradd --system --gid app --create-home app
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
USER app
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--proxy-headers"]
```

Build:

```bash
podman build -t localhost/qf-api:0.1.0 -f api/Containerfile api
```

### 4.3 Worker

Same base as API, different command:

```dockerfile
CMD ["python", "-m", "app.worker"]
```

---

## 5. Podman network and volumes

```bash
podman network create qf-net
podman volume create qf-pgdata
podman volume create qf-redisdata
podman volume create qf-miniodata
```

SELinux labels on bind mounts:

```bash
podman run ... -v /srv/queryandframe/data/postgres:/var/lib/postgresql/data:Z ...
```

---

## 6. Quadlet units

Rootless units live in `~/.config/containers/systemd/` for user `qf`.

### Database

`~/.config/containers/systemd/qf-db.container`

```ini
[Unit]
Description=Query & Frame PostgreSQL
After=network-online.target

[Container]
Image=docker.io/library/postgres:16-alpine
ContainerName=qf-db
Network=qf-net
Volume=qf-pgdata:/var/lib/postgresql/data:Z
Environment=POSTGRES_DB=queryandframe
Environment=POSTGRES_USER=qf
EnvironmentFile=/srv/queryandframe/env/db.env
HealthCmd=pg_isready -U qf -d queryandframe
HealthInterval=10s
HealthRetries=5
NoNewPrivileges=true
DropCapability=ALL
AddCapability=CHOWN
AddCapability=DAC_OVERRIDE
AddCapability=FOWNER
AddCapability=SETGID
AddCapability=SETUID

[Service]
Restart=always
TimeoutStartSec=120

[Install]
WantedBy=default.target
```

### Redis

```ini
[Unit]
Description=Query & Frame Redis
After=network-online.target

[Container]
Image=docker.io/library/redis:7-alpine
ContainerName=qf-redis
Network=qf-net
Volume=qf-redisdata:/data:Z
Command=redis-server --appendonly yes --maxmemory 256mb --maxmemory-policy allkeys-lru
HealthCmd=redis-cli ping
NoNewPrivileges=true
DropCapability=ALL

[Service]
Restart=always

[Install]
WantedBy=default.target
```

### API

```ini
[Unit]
Description=Query & Frame API
After=qf-db.service qf-redis.service
Requires=qf-db.service qf-redis.service

[Container]
Image=localhost/qf-api:0.1.0
ContainerName=qf-api
Network=qf-net
PublishPort=127.0.0.1:8000:8000
EnvironmentFile=/srv/queryandframe/env/api.env
Secret=db_password,type=env,target=DATABASE_PASSWORD
Secret=session_secret,type=env,target=SESSION_SECRET
HealthCmd=curl -fsS http://127.0.0.1:8000/v1/health || exit 1
HealthInterval=15s
NoNewPrivileges=true
DropCapability=ALL
ReadOnly=true
Tmpfs=/tmp:rw,size=64m
User=10001:10001

[Service]
Restart=always
TimeoutStartSec=120

[Install]
WantedBy=default.target
```

### Web

```ini
[Unit]
Description=Query & Frame Web
After=network-online.target

[Container]
Image=localhost/qf-web:0.1.0
ContainerName=qf-web
Network=qf-net
PublishPort=127.0.0.1:8080:8080
NoNewPrivileges=true
DropCapability=ALL
ReadOnly=true
Tmpfs=/tmp:rw,size=32m

[Service]
Restart=always

[Install]
WantedBy=default.target
```

### Caddy reverse proxy

```ini
[Unit]
Description=Query & Frame Caddy
After=qf-web.service qf-api.service
Requires=qf-web.service qf-api.service

[Container]
Image=docker.io/library/caddy:2-alpine
ContainerName=qf-caddy
Network=qf-net
PublishPort=80:80
PublishPort=443:443
Volume=/srv/queryandframe/caddy/Caddyfile:/etc/caddy/Caddyfile:Z
Volume=/srv/queryandframe/caddy/data:/data:Z
Volume=/srv/queryandframe/caddy/config:/config:Z
NoNewPrivileges=true
DropCapability=ALL
AddCapability=NET_BIND_SERVICE

[Service]
Restart=always

[Install]
WantedBy=default.target
```

`Caddyfile`

```caddy
app.queryandframe.com {
  encode zstd gzip

  handle /v1/* {
    reverse_proxy qf-api:8000
  }

  handle {
    reverse_proxy qf-web:8080
  }

  header {
    Strict-Transport-Security "max-age=63072000; includeSubDomains; preload"
    X-Content-Type-Options "nosniff"
    Referrer-Policy "strict-origin-when-cross-origin"
    Permissions-Policy "camera=(), microphone=(), geolocation=()"
    -Server
  }
}
```

Enable and start:

```bash
systemctl --user daemon-reload
systemctl --user enable --now qf-db qf-redis qf-api qf-web qf-caddy
systemctl --user status qf-api
journalctl --user -u qf-api -f
```

---

## 7. Database migrations

Use Alembic or a versioned SQL migration runner.

```bash
podman exec -it qf-api alembic upgrade head
```

Rules:

- Migrations are forward-only in production.
- Every migration is tested on a staging copy.
- Destructive changes are two-phase: add, backfill, switch, remove.
- Take a backup before a migration.
- Record the migration version in the release notes.

---

## 8. Secrets

- Podman secrets or systemd `EnvironmentFile` with `0600`.
- Never in an image layer, Git, or client bundle.
- Rotate session secret on a schedule and after any suspected compromise.
- Google client secret stored only on the API.
- Database password unique per environment.
- Worker has no database write credentials beyond its queue tables.

---

## 9. TLS and DNS

- DNS A/AAAA for `app`, `api`, `staging`.
- Caddy obtains and renews certificates automatically.
- HSTS after confirming HTTPS works on all subdomains.
- Redirect HTTP to HTTPS.
- Certificate expiry alert at 14 days.

---

## 10. Backups

### PostgreSQL

```bash
pg_dump -Fc -U qf -d queryandframe -f /srv/queryandframe/backups/qf-$(date +%F).dump
```

- Nightly full backup.
- WAL archiving for point-in-time recovery.
- Encrypt at rest; upload off-host.
- Retain 35 days.
- Restore test monthly.

### Object storage

- Versioning enabled.
- Replicate to a second bucket or host.
- Lifecycle policy for exports.

### Restore drill

```bash
createdb qf_restore
pg_restore -d qf_restore /srv/queryandframe/backups/qf-2026-12-01.dump
psql -d qf_restore -c "select count(*) from users;"
```

Record the time to restore and the verification result.

---

## 11. Observability

- **Logs:** journald → central log store. JSON logs. No PII.
- **Metrics:** node_exporter, postgres_exporter, cAdvisor (or Podman exporter), API `/metrics`.
- **Errors:** Sentry-compatible client and server.
- **Uptime:** external synthetic check on `/`, `/v1/health`, and a sample problem page.
- **Alerts:**
  - API 5xx > 1% for 5 min.
  - Grading queue > 100 for 5 min.
  - Sandbox failure > 2%.
  - DB disk > 80%.
  - Backup age > 26h.
  - Certificate < 14 days.

---

## 12. Release process

1. Merge to `main`.
2. CI: typecheck, build, content validation, e2e, accessibility, performance.
3. Build images with a version tag and digest.
4. Deploy to staging.
5. Run smoke tests and a backup restore check (weekly).
6. Tag release.
7. Pull and restart production units.
8. Verify health, logs, and a real problem.
9. Keep the previous image for rollback.

### Rollback

```bash
podman tag localhost/qf-api:previous localhost/qf-api:current
systemctl --user restart qf-api
```

For a database migration, rollback requires a tested down migration or a restore from the pre-migration backup. Prefer forward fixes.

---

## 13. Resource limits

| Service | CPU | Memory | Notes |
|---|---:|---:|---|
| web | 0.5 | 128 MB | static |
| api | 2 | 1 GB | bursty |
| worker | 2 | 2 GB | sandbox separate |
| postgres | 2 | 4 GB | tune shared_buffers |
| redis | 0.5 | 256 MB | cache/queue |
| caddy | 0.5 | 128 MB | TLS |

Set `--cpus`, `--memory`, and `--pids-limit` in Quadlet. Add disk quotas for volumes.

---

## 14. Health checks

| Service | Check |
|---|---|
| web | `GET /` returns 200; `GET /theme-init.js` returns 200 before CSS |
| api | `GET /v1/health` returns 200 |
| db | `pg_isready` |
| redis | `redis-cli ping` |
| caddy | `GET /v1/health` through proxy |
| worker | heartbeat key in Redis |
| sandbox | can run a trivial query and exit |

---

## 15. Troubleshooting

| Symptom | Likely cause | Fix |
|---|---|---|
| 502 from Caddy | API container down | `systemctl --user status qf-api`; logs |
| Web blank page | SPA fallback missing | Check nginx `try_files` |
| Dark mode flashes light | `/theme-init.js` missing or blocked | Check static asset, CSP, and script order in `index.html` |
| WASM fails to load | Wrong MIME or CSP | Serve `application/wasm`; check `script-src` |
| Pyodide fails | CDN blocked | Self-host assets or allow CDN in CSP |
| DB connection refused | Password/secret or network | Check `DATABASE_URL`, `podman logs qf-db` |
| Permission denied on volume | SELinux label | Add `:Z` |
| Migrations fail | Wrong version or lock | Check Alembic history; restore if needed |
| High memory | Sandbox or query | Add limits; inspect `podman stats` |

---

## 16. Go-live checklist

- [ ] DNS and TLS working.
- [ ] Google OAuth production client verified.
- [ ] Session secret and DB password rotated from staging.
- [ ] Migrations applied.
- [ ] Backups configured and restore tested.
- [ ] Alerts configured.
- [ ] CSP and headers verified.
- [ ] Rate limits verified.
- [ ] Smoke test: landing, sign-in, problem run, readout, evidence.
- [ ] Rollback image retained.
- [ ] Incident contacts published internally.
- [ ] Status page ready.
