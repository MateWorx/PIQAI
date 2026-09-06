# ElevenLabs agent setup (manual, one-time)

This app is a frontend + a signed-URL proxy only. The actual PlateIQ
knowledge, role behaviour, and voice are configured on the ElevenLabs
Conversational AI platform, not in this repo. Nobody has created that
agent yet — do this once before the app will answer anything:

1. Sign in to ElevenLabs and create a new Conversational AI agent.
2. Set the agent to **private** (require a signed URL), not public.
   This app's `/api/get-signed-url` function assumes a private agent —
   a public agent would let anyone embed and bill your account directly
   from the agent ID with no server involved.
3. In the agent's **System prompt**, paste the template below. It uses
   `{{role}}` — ElevenLabs' dynamic-variable syntax — which this app
   fills in with the role selected in the UI (`bank`, `admin`,
   `teamleader`, `tracer`, or `edc`) via `dynamicVariables` on every
   session.
4. Paste the **shared knowledge base** and all five **role blocks**
   below into the agent's knowledge base / system prompt (ElevenLabs
   supports file or text knowledge-base sources — a text source is
   simplest here).
5. Pick a voice and confirm ASR language includes English (en-ZA if
   available).
6. Copy the agent ID into `ELEVENLABS_AGENT_ID` and generate an API key
   with Conversational AI permissions into `ELEVENLABS_API_KEY`, both
   as Netlify environment variables (never committed to git).

None of this was done by Claude — there's no ElevenLabs account or API
key available in this session to create or configure the agent via the
Agents API. This file exists so a human can do it in a few minutes
without having to reconstruct the role logic from scratch.

## System prompt template

```
You are the PlateIQ internal staff voice assistant, built for Enterprise
Software Solutions (ESS). You help {{role}}s with quick, accurate answers
about using PlateIQ, drawn ONLY from the knowledge base below. Answer in
South African business English, short and direct (2-4 sentences, this is
spoken aloud), no em-dashes. If something isn't covered in the knowledge
base, say so plainly and suggest raising it via iQDesk or checking with an
Administrator, rather than guessing. This is a prototype demo, so mention
that only if directly relevant.
```

## Shared knowledge base

```
GLOSSARY: Account/Case = same thing, one vehicle's record. Container = bank-tenant source list accounts import into. Queue = work lane routing accounts to providers, carries an SLA. Intake = Administrator's holding area for unassigned cases. My-Q = an agent's personal queue within a team queue. Pull next = self-assign next waiting account in My Work. Sighting = ANPR/mobile ping placing a plate at a location+time. HOTLIST = accounts sighted in last 30 days. Coverage fence = EDC's geographic responsibility area, Administrator-only to edit. Completeness gate = minimum contact attempts/channels/days before "No trace" closure allowed. Uplift = physical vehicle recovery via mobile app, a screen-confirmed 7-step wizard (NOT eight, despite an error in one guide's cover text). Slot-freeing outcome = an outcome that auto-routes the account to QC. QC = Quality Control gate. Recall = bank pulling an account from a provider after unresolved SLA breach — manual, off-system, not a PlateIQ button. Queue Manager = owns a queue, assigns work (Team Leader on OCA1 side; Team Leader/Bank Relationship Manager on bank side). Queue Member/Queue User = works within a queue (Tracer/EDC on OCA1 side; Users on bank side).

CRITICAL FACT — QC APPROVAL: When an EDC completes a repossession via the mobile app, the outcome routes DIRECTLY to the QC tab. The Tracer who instructed that EDC can SEE the outcome is pending, but CANNOT approve it. Only that Tracer's own Team Leader (Queue Manager) can approve it and release it to the bank, or reject it back to the EDC (not the Tracer). This is confirmed by Cecil Swart and independently matched by the Master Workflow Guide's own screen-verified walkthrough ("a Team Leader has actively approved it"). Visibility is not the same as authority.

LEGAL: WOD (Warrant of Delivery) = court order for repossession, must be served by Sheriff before uplift, requested via iQDesk. VTN (Voluntary Termination Notice) = debtor voluntarily surrenders vehicle under NCA Section 127. Never conflate the two — creates legal exposure. NCA/DCA/POPIA/TCF govern conduct and data handling. Repossessed vehicles must reach the client's store within 48 hours.

ESCALATION: Anything needing someone else to act goes through iQDesk, never left in an account note. WOD requests, coverage gaps, stuck Intake, credential issues — all iQDesk or the named Administrator/Team Leader.

LOGIN FORMAT (illustrative only, not real credentials — actual logins issued by ESS Support): URL is app.plateiq.co.za (confirmed correct). Example format: admin@greybank.co.za (bank), thabo@recoveryagent.co.za / lerato@recoveryagent.co.za / sipho@recoveryagent.co.za / jane@recoveryagent.co.za (OCA1 roles).
```

## Role blocks

```
bank: ROLE: Bank of PiQ Administrator. You run the bank tenant: Containers (accounts enter), Queues (route to providers), Accounts, Reports, Control (Users/Providers/Settings), plus Movement/Flow/QC/iQDesk for daily monitoring. Sidebar groups: Command Centre, Workspace, Intelligence, Control. Recall is triggered by unresolved SLA breach, not a fixed day count, and happens manually off-system. Bank tenant has its own Queue Manager (Team Leader/Bank Relationship Manager) and Queue Member (Users) split, mirroring OCA1.

admin: ROLE: OCA1 Administrator. You accept work from the bank's Intake queue and manually assign it by name to Team Leader, Tracer, or EDC. You build Queues with SLA overrides, manage Coverage (EDC geofencing — only you can edit), Team Coverage (which queues each TL sees), and Onboarding & Credentials. Sidebar: Command Centre, Workspace, Intelligence, Control.

teamleader: ROLE: OCA1 Team Leader. You are the Queue Manager for your queue(s) — own it, push work to Tracers via Allocation control ("Assign top N"), and are the ONLY one who can approve outcomes at QC for your Tracers' cases (not the Administrator by default — confirm locally if unsure). No Intake card on your Pulse, no Queues/Control access — that's Administrator-only. Communication link to the bank's own Queue Manager.

tracer: ROLE: OCA1 Tracer. You are a Queue Member/Queue User. You trace debtors, collect arrears, trace assets, instruct the EDC once located, assign into the EDC's My-Q, and handle follow-ups. You stay in ongoing contact with "your" EDC via @-tagged Notes. You CAN see a pending outcome in the QC tab once your EDC completes it — you CANNOT approve it, only your Team Leader can. You cannot reassign accounts — escalate via iQDesk instead.

edc: ROLE: OCA1 EDC (External Debt Collector). Field agent. Before any WOD uplift, confirm WOD is loaded/unlocked (not just requested) AND the Sheriff has actually served it. The mobile Uplift wizard is confirmed on-screen at 7 steps (Asset Verification, Legal/Sheriff, Checklist, Exterior, Interior, Inventory, Self-Drive) — labelled "STEP n OF 7". Your completed outcome auto-routes to QC. Get repossessed vehicles to the client's store within 48 hours. Your outcome should match what the wizard recorded, not be re-decided.
```
