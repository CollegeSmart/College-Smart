// Emails priyanka@college-smart.com when a new lead is saved.
// Called by a database trigger with {id}. It only acts on a lead that is
// less than 10 minutes old and not yet notified, so it can't be abused to
// send arbitrary mail or repeat notifications.
// Needs the Edge Function secret RESEND_API_KEY (set in the Supabase dashboard).
// Optional secrets: LEAD_NOTIFY_TO (comma-separated), LEAD_NOTIFY_FROM.
import { createClient } from "npm:@supabase/supabase-js@2";

const TO = (Deno.env.get("LEAD_NOTIFY_TO") ?? "priyanka@college-smart.com").split(",").map((s) => s.trim()).filter(Boolean);
const FROM = Deno.env.get("LEAD_NOTIFY_FROM") ?? "College Smart Leads <onboarding@resend.dev>";

function resendKey(): string | undefined {
  const direct = Deno.env.get("RESEND_API_KEY")?.trim();
  if (direct) return direct;
  const env = Deno.env.toObject();
  // Accept a secret saved under a slightly different name (e.g. "Resend key", "RESEND_API_KEY ").
  for (const [name, value] of Object.entries(env)) {
    const v = (value ?? "").trim();
    if (/resend/i.test(name) && v) return v;
  }
  for (const value of Object.values(env)) {
    const v = (value ?? "").trim();
    if (/^re_[A-Za-z0-9_]{10,}$/.test(v)) return v;
  }
  console.log("No Resend key found. Custom secret names:", Object.keys(env).filter((n) => !/^(SUPABASE_|SB_|DENO_|PATH$|HOME$|HOSTNAME$|PWD$|LANG$|TZ$)/.test(n)).join(", "));
  return undefined;
}

const esc = (v: unknown) =>
  String(v ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]!));
const label = (k: string) => k.replace(/[_-]+/g, " ").replace(/\b\w/g, (c) => c.toUpperCase());

Deno.serve(async (req) => {
  if (req.method !== "POST") return new Response("Method not allowed", { status: 405 });
  let id: unknown;
  try { ({ id } = await req.json()); } catch { return new Response("Bad request", { status: 400 }); }
  if (typeof id !== "string" || !/^[0-9a-f-]{36}$/i.test(id)) return new Response("Bad request", { status: 400 });

  const key = resendKey();
  if (!key) return new Response("Email not configured", { status: 503 });

  const sb = createClient(Deno.env.get("SUPABASE_URL")!, Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!, { auth: { persistSession: false } });
  const since = new Date(Date.now() - 10 * 60 * 1000).toISOString();
  const { data: lead, error } = await sb.from("leads")
    .update({ notified_at: new Date().toISOString() })
    .eq("id", id).is("notified_at", null).gte("created_at", since)
    .select("id,created_at,form,name,email,phone,city,details").maybeSingle();
  if (error) { console.error(error); return new Response("DB error", { status: 500 }); }
  if (!lead) return new Response("Nothing to send");

  const rows: [string, unknown][] = [["Name", lead.name], ["Email", lead.email], ["Phone", lead.phone], ["City", lead.city], ["Form", lead.form]];
  if (lead.details && typeof lead.details === "object") {
    for (const [k, v] of Object.entries(lead.details as Record<string, unknown>)) {
      if (v === null || v === "" || (Array.isArray(v) && !v.length)) continue;
      rows.push([label(k), Array.isArray(v) ? v.join(", ") : typeof v === "object" ? JSON.stringify(v) : v]);
    }
  }
  const when = new Date(lead.created_at).toLocaleString("en-IN", { timeZone: "Asia/Kolkata", dateStyle: "medium", timeStyle: "short" });
  const phoneDigits = String(lead.phone ?? "").replace(/\D/g, "");
  const wa = phoneDigits ? `https://wa.me/${phoneDigits.length === 10 ? "91" + phoneDigits : phoneDigits}` : "";
  const html = `<div style="font-family:Arial,sans-serif;max-width:600px;color:#111">
<h2 style="margin:0 0 4px;color:#004884">New lead: ${esc(lead.name) || "(no name)"}</h2>
<p style="margin:0 0 16px;color:#555">${esc(lead.form) || "Website form"} &middot; ${esc(when)} IST</p>
<table style="border-collapse:collapse;width:100%">${rows.filter(([, v]) => v !== null && v !== undefined && v !== "").map(([k, v]) =>
    `<tr><td style="padding:8px 10px;border:1px solid #e3e8ee;background:#f6f9fc;font-weight:bold;width:34%;vertical-align:top">${esc(k)}</td><td style="padding:8px 10px;border:1px solid #e3e8ee;white-space:pre-line">${esc(v)}</td></tr>`).join("")}</table>
<p style="margin:18px 0 0">${lead.email ? `<a href="mailto:${esc(lead.email)}" style="background:#004884;color:#fff;padding:10px 16px;border-radius:8px;text-decoration:none;margin-right:8px">Reply by email</a>` : ""}${wa ? `<a href="${esc(wa)}" style="background:#25D366;color:#fff;padding:10px 16px;border-radius:8px;text-decoration:none;margin-right:8px">WhatsApp</a>` : ""}<a href="https://www.college-smart.com/#leads" style="color:#004884">See all leads</a></p>
</div>`;
  const text = rows.map(([k, v]) => `${k}: ${v ?? ""}`).join("\n") + `\n\nReceived ${when} IST\nAll leads: https://www.college-smart.com/#leads`;

  const r = await fetch("https://api.resend.com/emails", {
    method: "POST",
    headers: { Authorization: `Bearer ${key}`, "Content-Type": "application/json" },
    body: JSON.stringify({
      from: FROM, to: TO,
      subject: `New lead: ${lead.name || "Website enquiry"}${lead.form ? " (" + lead.form + ")" : ""}`,
      html, text,
      ...(lead.email ? { reply_to: lead.email } : {}),
    }),
  });
  if (!r.ok) {
    const msg = await r.text();
    console.error("Resend error", r.status, msg);
    await sb.from("leads").update({ notified_at: null }).eq("id", lead.id);
    return new Response("Email failed: " + r.status, { status: 502 });
  }
  return new Response("Sent");
});
