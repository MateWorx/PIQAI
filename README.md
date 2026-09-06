# PIQAI
Voice support agent for PlateIQ

A role-based voice/text assistant for PlateIQ staff (Bank Administrator,
OCA1 Administrator, Team Leader, Tracer, EDC), built on the ElevenLabs
Conversational AI platform and deployed as a static Netlify app with one
serverless function.

## Architecture

- `index.html` / `src/` — the frontend: role picker, mic button, live
  transcript, text fallback. Built with Vite.
- `netlify/functions/get-signed-url.js` — the only server-side code.
  Holds the ElevenLabs API key and exchanges it for a short-lived signed
  WebSocket URL, so the key never reaches the browser. The frontend
  fetches `/api/get-signed-url` (redirected to this function by
  `netlify.toml`) before starting each session.
- The PlateIQ knowledge base, system prompt, and voice are **not** in
  this repo — they live in the ElevenLabs agent's own configuration.
  See `docs/agent-setup.md` for the exact text to paste in and why.

## Status — what's built vs. what's still manual

Built and in this repo:
- Frontend app (mic-first voice UI + typed fallback), wired to
  `@elevenlabs/client`'s `Conversation.startSession`.
- The signed-URL Netlify function.
- Netlify build/redirect config.

Not done, and can't be done from here — no ElevenLabs account or API key
is available in this environment:
- The ElevenLabs agent itself hasn't been created. Follow
  `docs/agent-setup.md` to create it, set it private, paste in the
  system prompt and knowledge base, and pick a voice.
- Nothing here has been run against a live agent, so the session flow
  (signed URL → connect → role dynamic variable → transcript) is built
  against ElevenLabs' documented `@elevenlabs/client` API but not yet
  verified end-to-end against a real conversation.

## Local development

```bash
npm install
netlify dev   # requires the Netlify CLI; runs the Vite app + function together
```

Set `ELEVENLABS_API_KEY` and `ELEVENLABS_AGENT_ID` in a local `.env`
(see `.env.example`) or in `netlify dev`'s environment — never commit
real values.

## Deploying

Push to a Netlify site connected to this repo, then set
`ELEVENLABS_API_KEY` and `ELEVENLABS_AGENT_ID` under Site configuration
→ Environment variables. `netlify.toml` defines the build (`npm run
build`, publish `dist`, functions in `netlify/functions`).
