// GET /api/health
// Health check for the frontend itself. Docker and monitoring tools will use it
// later, the same way they use /health on the Python API.
export function GET() {
  return Response.json({ status: "ok" });
}
