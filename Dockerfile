# ─────────────────────────────────────────────────────────────────────────────
# Dockerfile — ecommerce_mcp
#
# Builds the MCP server container.
# The server runs on port 8001 using streamable-http transport.
# Nginx on the EC2 instance proxies  /mcp/ → this container:8001
#
# Build:  docker build -t chatram-mcp .
# Run:    docker run -p 8001:8001 \
#           -e DJANGO_BASE_URL=http://backend:8000/ \
#           chatram-mcp
# ─────────────────────────────────────────────────────────────────────────────

FROM python:3.11-slim

# ── System deps ───────────────────────────────────────────────────────────────
RUN apt-get update && apt-get install -y --no-install-recommends \
        curl \
    && rm -rf /var/lib/apt/lists/*

# ── Working directory ─────────────────────────────────────────────────────────
WORKDIR /app

# ── Python dependencies (cached layer) ───────────────────────────────────────
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# ── Source code ───────────────────────────────────────────────────────────────
COPY . .

# ── Non-root user for security ────────────────────────────────────────────────
RUN useradd -m -u 1000 mcpuser && chown -R mcpuser /app
USER mcpuser

# ── Port ─────────────────────────────────────────────────────────────────────
EXPOSE 8001

# ── Health check ─────────────────────────────────────────────────────────────
# FastMCP's streamable-http responds to GET /mcp with 200 or 405
HEALTHCHECK --interval=30s --timeout=10s --start-period=20s --retries=3 \
  CMD curl -sf http://localhost:8001/mcp || exit 1

# ── Start server ──────────────────────────────────────────────────────────────
CMD ["python", "server.py"]
