import { NextResponse } from "next/server";
import { listTickets, triageTicket } from "@/lib/itsm";

export async function GET() {
  return NextResponse.json({ tickets: listTickets() });
}

export async function POST(request: Request) {
  const body = await request.json();
  if (!body?.subject || !body?.description) {
    return NextResponse.json({ error: "subject and description are required" }, { status: 400 });
  }
  const ticket = triageTicket({
    subject: String(body.subject),
    description: String(body.description),
    requesterRole: String(body.requesterRole ?? "employee"),
  });
  return NextResponse.json({ ticket }, { status: 201 });
}
