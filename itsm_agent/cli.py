"""CLI entry point for Enterprise ITSM & Helpdesk Agent Kit."""

from __future__ import annotations

import argparse
import json
import sys
from typing import List, Optional

from .rbac import RBACPolicyEngine
from .runbooks import RunbookMatcher
from .triage import TicketClassifier


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="itsm-agent",
        description="Enterprise ITSM Ticket Triage, RBAC Guardrail & Runbook CLI",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    triage = sub.add_parser("triage", help="Classify a helpdesk ticket and match runbook")
    triage.add_argument("--subject", required=True)
    triage.add_argument("--description", required=True)

    auth = sub.add_parser("authorize", help="Check RBAC policy for an agent action")
    auth.add_argument("--role", required=True)
    auth.add_argument("--action", required=True)
    auth.add_argument("--manager-approved", action="store_true")

    return parser


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command == "triage":
        classifier = TicketClassifier()
        matcher = RunbookMatcher()
        triage_res = classifier.classify(args.subject, args.description)
        runbook = matcher.match(f"{args.subject} {args.description}")
        output = {
            "triage": triage_res.to_dict(),
            "runbook": runbook.to_dict() if runbook else None,
        }
        print(json.dumps(output, indent=2))
        return 0
    if args.command == "authorize":
        engine = RBACPolicyEngine()
        decision = engine.authorize(
            role=args.role,
            action=args.action,
            manager_approved=args.manager_approved,
        )
        print(json.dumps(decision.to_dict(), indent=2))
        return 0 if decision.allowed else 2
    return 1


if __name__ == "__main__":
    sys.exit(main())
