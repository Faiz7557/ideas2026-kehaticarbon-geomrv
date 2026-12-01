---
title: KehatiCarbon GeoMRV API
emoji: 🌳
colorFrom: green
colorTo: gray
sdk: docker
app_port: 7860
pinned: false
---

FastAPI backend of the KehatiCarbon GeoMRV prototype (IDEAS 2026). Source: https://github.com/Faiz7557/ideas2026-kehaticarbon-geomrv (`prototype/api`).

Health check: `/v1/healthz`. Configure in Settings → Variables and secrets: `DATABASE_URL`, `JWT_SECRET`, `SUPABASE_SERVICE_KEY` (secrets); `SUPABASE_URL`, `COOKIE_SECURE=true`, `CORS_ORIGINS` (variables).
