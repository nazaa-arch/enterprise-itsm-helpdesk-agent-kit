"""Unit tests for Enterprise ITSM & Helpdesk Agent Kit."""

import io
import json
import unittest
from contextlib import redirect_stdout
from datetime import datetime, timezone

from itsm_agent.cli import main as cli_main
from itsm_agent.rbac import RBACPolicyEngine
from itsm_agent.runbooks import RunbookMatcher
from itsm_agent.triage import TicketClassifier


class TestITSMAgentKit(unittest.TestCase):
    def setUp(self) -> None:
        self.classifier = TicketClassifier()
        self.rbac = RBACPolicyEngine()
        self.matcher = RunbookMatcher()

    def test_p1_outage_triage_and_sla(self) -> None:
        base_time = datetime(2026, 12, 6, 10, 0, 0, tzinfo=timezone.utc)
        res = self.classifier.classify(
            "Production down on checkout cluster",
            "Database outage affecting all customers",
            created_at=base_time,
        )
        self.assertEqual(res.priority, "P1")
        self.assertEqual(res.category, "infrastructure")
        self.assertEqual(res.assigned_queue, "SRE-Infra-Oncall")
        self.assertEqual(res.sla_hours, 1)
        self.assertEqual(res.sla_deadline_utc, "2026-12-06T11:00:00+00:00")

    def test_p2_vpn_and_runbook_match(self) -> None:
        res = self.classifier.classify("VPN down for remote team", "Cannot connect to WireGuard tunnel")
        self.assertEqual(res.priority, "P2")
        self.assertEqual(res.category, "network_vpn")
        rb = self.matcher.match("VPN down WireGuard tunnel")
        self.assertIsNotNone(rb)
        self.assertEqual(rb.runbook_id, "RB-002")

    def test_rbac_blocks_privilege_escalation_without_manager_approval(self) -> None:
        # Employee cannot grant admin role at all
        d1 = self.rbac.authorize("employee", "grant_admin_role", manager_approved=True)
        self.assertFalse(d1.allowed)

        # IAM admin without manager approval is blocked
        d2 = self.rbac.authorize("iam_admin", "grant_admin_role", manager_approved=False)
        self.assertFalse(d2.allowed)
        self.assertTrue(d2.requires_manager_approval)

        # IAM admin WITH manager approval is allowed
        d3 = self.rbac.authorize("iam_admin", "grant_admin_role", manager_approved=True)
        self.assertTrue(d3.allowed)

    def test_rbac_allows_self_service_password_reset_for_employee(self) -> None:
        dec = self.rbac.authorize("employee", "reset_own_password")
        self.assertTrue(dec.allowed)
        self.assertFalse(dec.requires_manager_approval)

    def test_unknown_role_denied(self) -> None:
        dec = self.rbac.authorize("guest_contractor", "create_ticket")
        self.assertFalse(dec.allowed)

    def test_cli_triage_and_authorize(self) -> None:
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = cli_main(
                [
                    "triage",
                    "--subject",
                    "Need password reset",
                    "--description",
                    "Locked out of corporate SSO portal",
                ]
            )
        self.assertEqual(rc, 0)
        data = json.loads(buf.getvalue())
        self.assertEqual(data["triage"]["category"], "security_access")
        self.assertEqual(data["runbook"]["runbook_id"], "RB-001")

        buf2 = io.StringIO()
        with redirect_stdout(buf2):
            rc2 = cli_main(["authorize", "--role", "iam_admin", "--action", "grant_admin_role"])
        self.assertEqual(rc2, 2)
        self.assertFalse(json.loads(buf2.getvalue())["allowed"])


if __name__ == "__main__":
    unittest.main()
