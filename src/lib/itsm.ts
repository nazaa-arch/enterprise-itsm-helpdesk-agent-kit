export type Priority = "P1" | "P2" | "P3" | "P4";

export interface TriagedTicket {
  ticketId: string;
  subject: string;
  description: string;
  requesterRole: string;
  priority: Priority;
  category: string;
  assignedQueue: string;
  slaHours: number;
  requiresManagerApproval: boolean;
  suggestedRunbook: string | null;
  createdAt: string;
}

const SLA_HOURS: Record<Priority, number> = {
  P1: 1,
  P2: 4,
  P3: 24,
  P4: 72,
};

const tickets: TriagedTicket[] = [
  {
    ticketId: "INC-1001",
    subject: "VPN down for Jakarta engineering team",
    description: "WireGuard gateway timing out since 08:30 WIB.",
    requesterRole: "employee",
    priority: "P2",
    category: "network_vpn",
    assignedQueue: "NetOps-Desk",
    slaHours: 4,
    requiresManagerApproval: false,
    suggestedRunbook: "RB-002: Corporate VPN Connectivity Troubleshooting",
    createdAt: "2026-12-06T08:35:00Z",
  },
];

export function listTickets(): TriagedTicket[] {
  return [...tickets];
}

export function triageTicket(input: {
  subject: string;
  description: string;
  requesterRole: string;
}): TriagedTicket {
  const text = `${input.subject} ${input.description}`.toLowerCase();
  let priority: Priority = "P4";
  if (/production down|outage|breach|ransomware/.test(text)) priority = "P1";
  else if (/degraded|timeout|cannot login|vpn down/.test(text)) priority = "P2";
  else if (/password|access|admin role|install/.test(text)) priority = "P3";

  let category = "workplace_app";
  let assignedQueue = "IT-Helpdesk-L1";
  if (/admin|role|permission|sso|mfa|password|access/.test(text)) {
    category = "security_access";
    assignedQueue = "IAM-Security-Ops";
  } else if (/production|outage|server|database|timeout/.test(text)) {
    category = "infrastructure";
    assignedQueue = "SRE-Infra-Oncall";
  } else if (/vpn|wifi|firewall|dns|network/.test(text)) {
    category = "network_vpn";
    assignedQueue = "NetOps-Desk";
  }

  const requiresManagerApproval = /admin role|root access|grant admin|production db|disable mfa/.test(text);
  let suggestedRunbook: string | null = null;
  if (/password|sso|locked/.test(text)) suggestedRunbook = "RB-001: Self-Service Password Reset";
  else if (/vpn|dns|tunnel/.test(text)) suggestedRunbook = "RB-002: Corporate VPN Troubleshooting";
  else if (requiresManagerApproval) suggestedRunbook = "RB-003: Privileged Access (Manager Approval)";

  const record: TriagedTicket = {
    ticketId: `INC-${1000 + tickets.length + 1}`,
    subject: input.subject,
    description: input.description,
    requesterRole: input.requesterRole,
    priority,
    category,
    assignedQueue,
    slaHours: SLA_HOURS[priority],
    requiresManagerApproval,
    suggestedRunbook,
    createdAt: new Date().toISOString(),
  };
  tickets.unshift(record);
  return record;
}
