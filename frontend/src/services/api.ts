export async function isApiRunning(): Promise<boolean> {
  try {
    const reply = await fetch("/api/v1/health");
    if (!reply.ok) return false;
    const body = await reply.json();
    return body.status === "ok";
  } catch {
    return false;
  }
}
