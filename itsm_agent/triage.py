"""Ticket triage classifier, SLA deadline calculator, and routing engine."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, Optional

SLA_HOURS_BY_PRIORITY: Dict[str, int] = {
    "P1": 1,
    "P2": 4,
    "P3": 24,
    "P4": 72,
}

CATEGORY_QUEUES: Dict[str, str] = {
    "security_access": "IAM-Security-Ops",
    "infrastructure": "SRE-Infra-Oncall",
    "network_vpn": "NetOps-Desk",
    "workplace_app": "IT-Helpdesk-L1",
}


@dataclass
class TriageResult:
    priority: str
    category: str
    assigned_queue: str
    sla_hours: int
    sla_deadline_utc: str
    requires_privileged_action: bool
    reason: str

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


class TicketClassifier:
    """Rule-based ITSM ticket classifier with SLA deadline calculation."""

    def classify(
        self,
        subject: str,
        description: str,
        created_at: Optional[datetime] = None,
    ) -> TriageResult:
        text = f"{subject} {description}".lower()
        now = created_at or datetime.now(timezone.utc)

        # Priority detection (P1..P4)
        if any(k in text for k in ("production down", "outage", "breach", "ransomware", "data leak", "p1")):
            priority = "P1"
            reason = "Critical production outage or security incident keywords detected."
        elif any(k in text for k in ("degraded", "timeout", "cannot login", "vpn down", "payment error", "p2")):
            priority = "P2"
            reason = "High-impact service degradation or login/VPN disruption detected."
        elif any(k in text for k in ("password reset", "access request", "admin role", "install", "printer")):
            priority = "P3"
            reason = "Standard IT service request or access provisioning ticket."
        else:
            priority = "P4"
            reason = "Low-urgency general inquiry or informational request."

        # Category & queue routing
        if any(k in text for k in ("admin", "role", "permission", "sso", "mfa", "breach", "password", "access")):
            category = "security_access"
        elif any(k in text for k in ("production", "outage", "server", "database", "kubernetes", "timeout")):
            category = "infrastructure"
        elif any(k in text for k in ("vpn", "wifi", "firewall", "dns", "network")):
            category = "network_vpn"
        else:
            category = "workplace_app"

        requires_priv = any(
            k in text
            for k in ("admin role", "root access", "production db", "grant admin", "elevate privilege", "disable mfa")
        )

        sla_hours = SLA_HOURS_BY_PRIORITY[priority]
        deadline = (now + timedelta(hours=sla_hours)).isoformat()

        return TriageResult(
            priority=priority,
            category=category,
            assigned_queue=CATEGORY_QUEUES[category],
            sla_hours=sla_hours,
            sla_deadline_utc=deadline,
            requires_privileged_action=requires_priv,
            reason=reason,
        )
