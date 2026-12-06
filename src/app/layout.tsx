import type { Metadata } from "next";
import React from "react";

export const metadata: Metadata = {
  title: "Enterprise ITSM & Helpdesk Agent Kit",
  description: "Ticket triage console with SLA routing, RBAC guardrails, and self-service runbooks.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body style={{ fontFamily: "system-ui, sans-serif", margin: 0, background: "#0e1117", color: "#eef2f6" }}>
        {children}
      </body>
    </html>
  );
}
