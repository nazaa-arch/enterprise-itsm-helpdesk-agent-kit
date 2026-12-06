"""RBAC access guardrail engine for ITSM agent actions."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any, Dict, Set

PRIVILEGED_ACTIONS: Set[str] = {
    "grant_admin_role",
    "modify_firewall_rule",
    "export_production_db",
    "disable_mfa",
    "elevate_privilege",
}

ROLE_PERMISSIONS: Dict[str, Set[str]] = {
    "employee": {"reset_own_password", "request_vpn_profile", "create_ticket"},
    "helpdesk_l1": {
        "reset_own_password",
        "reset_user_password",
        "unlock_account",
        "request_vpn_profile",
        "create_ticket",
    },
    "sre_admin": {
        "reset_user_password",
        "unlock_account",
        "restart_service",
        "modify_firewall_rule",
        "export_production_db",
    },
    "iam_admin": {
        "reset_user_password",
        "unlock_account",
        "grant_admin_role",
        "disable_mfa",
        "elevate_privilege",
    },
}


@dataclass
class AccessDecision:
    allowed: bool
    role: str
    action: str
    requires_manager_approval: bool
    reason: str

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


class RBACPolicyEngine:
    """Blocks unauthorized privilege-escalation actions unless role + manager approval are verified."""

    def authorize(
        self,
        role: str,
        action: str,
        manager_approved: bool = False,
    ) -> AccessDecision:
        allowed_actions = ROLE_PERMISSIONS.get(role)
        if allowed_actions is None:
            return AccessDecision(
                allowed=False,
                role=role,
                action=action,
                requires_manager_approval=action in PRIVILEGED_ACTIONS,
                reason=f"Unknown role '{role}'. Access denied by default.",
            )

        is_privileged = action in PRIVILEGED_ACTIONS
        if action not in allowed_actions:
            return AccessDecision(
                allowed=False,
                role=role,
                action=action,
                requires_manager_approval=is_privileged,
                reason=f"Role '{role}' is not permitted to perform '{action}'.",
            )

        if is_privileged and not manager_approved:
            return AccessDecision(
                allowed=False,
                role=role,
                action=action,
                requires_manager_approval=True,
                reason=f"Action '{action}' is privileged and requires explicit manager approval.",
            )

        return AccessDecision(
            allowed=True,
            role=role,
            action=action,
            requires_manager_approval=is_privileged,
            reason=f"Action '{action}' authorized for role '{role}'.",
        )
