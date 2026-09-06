// Server-side only: talks to ElevenLabs with our API key and hands the
// browser a short-lived signed URL instead. The API key never reaches
// the client. See https://elevenlabs.io/docs/api-reference/conversations/get-signed-url

export async function handler(event) {
  if (event.httpMethod !== "GET") {
    return { statusCode: 405, body: "Method not allowed" };
  }

  const apiKey = process.env.ELEVENLABS_API_KEY;
  const agentId = process.env.ELEVENLABS_AGENT_ID;
  if (!apiKey || !agentId) {
    return {
      statusCode: 500,
      body: JSON.stringify({
        error: "Server is missing ELEVENLABS_API_KEY or ELEVENLABS_AGENT_ID",
      }),
    };
  }

  const url = new URL("https://api.elevenlabs.io/v1/convai/conversation/get-signed-url");
  url.searchParams.set("agent_id", agentId);

  const upstream = await fetch(url, {
    headers: { "xi-api-key": apiKey },
  });

  if (!upstream.ok) {
    const detail = await upstream.text();
    return {
      statusCode: 502,
      body: JSON.stringify({ error: "ElevenLabs signed-url request failed", detail }),
    };
  }

  const data = await upstream.json();
  return {
    statusCode: 200,
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ signedUrl: data.signed_url }),
  };
}
