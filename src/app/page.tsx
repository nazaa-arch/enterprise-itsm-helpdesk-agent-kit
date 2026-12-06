"use client";

import React, { useEffect, useState } from "react";
import type { TriagedTicket } from "@/lib/itsm";

export default function ITSMConsolePage() {
  const [tickets, setTickets] = useState<TriagedTicket[]>([]);
  const [subject, setSubject] = useState("Request admin role on production DB");
  const [description, setDescription] = useState("Need temporary grant admin access to investigate latency.");
  const [requesterRole, setRequesterRole] = useState("employee");

  async function refresh() {
    const res = await fetch("/api/tickets");
    const data = await res.json();
    setTickets(data.tickets ?? []);
  }

  useEffect(() => {
    refresh();
  }, []);

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    await fetch("/api/tickets", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ subject, description, requesterRole }),
    });
    await refresh();
  }

  return (
    <main style={{ maxWidth: 940, margin: "0 auto", padding: "32px 20px" }}>
      <h1 style={{ marginTop: 0 }}>Enterprise ITSM &amp; Helpdesk Agent Console</h1>
      <p style={{ color: "#9aa5b8" }}>
        Automated P1-P4 ticket triage, SLA routing, RBAC privilege-escalation guardrails, and self-service runbooks.
      </p>

      <form
        onSubmit={handleSubmit}
        style={{ display: "grid", gap: 12, padding: 20, borderRadius: 12, background: "#161b22", marginBottom: 24 }}
      >
        <div style={{ display: "grid", gridTemplateColumns: "2fr 1fr", gap: 12 }}>
          <input value={subject} onChange={(e) => setSubject(e.target.value)} placeholder="Ticket subject" required />
          <select value={requesterRole} onChange={(e) => setRequesterRole(e.target.value)}>
            <option value="employee">Employee</option>
            <option value="helpdesk_l1">Helpdesk L1</option>
            <option value="sre_admin">SRE Admin</option>
            <option value="iam_admin">IAM Admin</option>
          </select>
        </div>
        <textarea value={description} onChange={(e) => setDescription(e.target.value)} rows={2} required />
        <button type="submit" style={{ padding: "10px 16px", cursor: "pointer" }}>
          Triage &amp; Route Ticket
        </button>
      </form>

      <section>
        <h2>Triaged Queue ({tickets.length})</h2>
        <div style={{ display: "grid", gap: 12 }}>
          {tickets.map((t) => (
            <div key={t.ticketId} style={{ padding: 16, borderRadius: 10, background: "#161b22" }}>
              <div style={{ display: "flex", justifyContent: "space-between", fontWeight: 600 }}>
                <span>
                  {t.ticketId} &bull; [{t.priority}] {t.subject}
                </span>
                <span>
                  {t.assignedQueue} (SLA {t.slaHours}h)
                </span>
              </div>
              <p style={{ margin: "6px 0", color: "#b5c0d0" }}>{t.description}</p>
              <div style={{ fontSize: 13, color: t.requiresManagerApproval ? "#f59e0b" : "#34d399" }}>
                {t.requiresManagerApproval
                  ? "RBAC Guardrail: Privileged action — Manager Approval Required"
                  : "RBAC Guardrail: Standard self-service / L1 workflow"}
                {t.suggestedRunbook ? ` | Runbook: ${t.suggestedRunbook}` : ""}
              </div>
            </div>
          ))}
        </div>
      </section>
    </main>
  );
}
