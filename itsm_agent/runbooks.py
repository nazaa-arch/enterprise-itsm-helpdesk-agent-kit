"""Self-service runbook matcher for common enterprise helpdesk tickets."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any, Dict, List, Optional


@dataclass
class Runbook:
    runbook_id: str
    title: str
    keywords: List[str]
    steps: List[str]
    automated_action: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


DEFAULT_RUNBOOKS: List[Runbook] = [
    Runbook(
        runbook_id="RB-001",
        title="Self-Service Password Reset & Account Unlock",
        keywords=["password", "locked", "unlock", "cannot login", "sso"],
        steps=[
            "Verify user identity via registered MFA device.",
            "Trigger SSO self-service password reset link.",
            "Confirm login succeeds on corporate portal.",
        ],
        automated_action="reset_own_password",
    ),
    Runbook(
        runbook_id="RB-002",
        title="Corporate VPN Connectivity Troubleshooting",
        keywords=["vpn", "tunnel", "dns", "remote access", "wireguard"],
        steps=[
            "Check active VPN client version and certificate expiry.",
            "Flush local DNS cache and reconnect to nearest gateway.",
            "Escalate to NetOps-Desk if packet loss exceeds 5%.",
        ],
        automated_action="request_vpn_profile",
    ),
    Runbook(
        runbook_id="RB-003",
        title="Privileged Access Request (Manager Approval Flow)",
        keywords=["admin role", "grant admin", "root access", "elevate privilege", "production db"],
        steps=[
            "Create just-in-time (JIT) access request ticket.",
            "Route to direct manager and IAM-Security-Ops for approval.",
            "Provision time-boxed access (max 4 hours) with full audit logging.",
        ],
        automated_action="grant_admin_role",
    ),
]


class RunbookMatcher:
    def __init__(self, runbooks: Optional[List[Runbook]] = None) -> None:
        self.runbooks = runbooks or list(DEFAULT_RUNBOOKS)

    def match(self, text: str) -> Optional[Runbook]:
        lower = text.lower()
        best_rb: Optional[Runbook] = None
        best_score = 0
        for rb in self.runbooks:
            score = sum(1 for kw in rb.keywords if kw in lower)
            if score > best_score:
                best_score = score
                best_rb = rb
        return best_rb
