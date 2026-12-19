# Enterprise ITSM & Helpdesk Agent Kit

[![CI](https://github.com/nazaa-arch/enterprise-itsm-helpdesk-agent-kit/actions/workflows/ci.yml/badge.svg)](https://github.com/nazaa-arch/enterprise-itsm-helpdesk-agent-kit/actions/workflows/ci.yml) ![Update](https://img.shields.io/badge/label-update%20%7C%202026--12--19-2ea44f) ![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)

Starter kit ITSM & Helpdesk AI Agent berbasis **TypeScript/Next.js + Python** untuk triase tiket otomatis (P1-P4), routing SLA, guardrail akses **RBAC** anti eskalasi hak akses tanpa persetujuan manajer, serta pencocokan runbook self-service.

## Fitur Utama / Key Features
- **Ticket Classifier & SLA Router (`itsm_agent/triage.py`)**: Mengklasifikasikan prioritas `P1-P4`, kategori (`security_access`, `infrastructure`, `network_vpn`, `workplace_app`), antrean tujuan, serta tenggat SLA otomatis.
- **RBAC Policy Guardrail (`itsm_agent/rbac.py`)**: Memblokir aksi berhak akses tinggi (`grant_admin_role`, `export_production_db`, `disable_mfa`) jika peran tidak sesuai atau belum mendapat persetujuan manajer (`--manager-approved`).
- **Self-Service Runbook Matcher (`itsm_agent/runbooks.py`)**: Mencocokkan tiket dengan langkah remedi self-service (`RB-001` s.d. `RB-003`).
- **Next.js 15 Triage Console & API (`src/app/`)**: UI konsol triase tiket dan endpoint `/api/tickets`.

## Penggunaan / Usage

### Python CLI (Zero Dependencies)
```bash
python -m itsm_agent.cli triage \
  --subject "VPN down for remote team" \
  --description "Cannot connect to WireGuard gateway"

python -m itsm_agent.cli authorize \
  --role iam_admin \
  --action grant_admin_role \
  --manager-approved
```

### Next.js Console
```bash
npm install
npm run dev
```

## Menjalankan Pengujian / Running Tests
```bash
python -m unittest discover -s tests -v
```

## License
MIT License - Copyright (c) 2026 Muhammad Naza Firmansyah
