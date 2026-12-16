FROM python:3.12-slim

ENV TZ=Asia/Taipei PYTHONUNBUFFERED=1 MCP_HOST=0.0.0.0 MCP_PORT=8000
WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY mcp_server ./mcp_server
COPY skills ./skills
COPY contracts ./contracts

# Streamable HTTP MCP endpoint: http://<host>:8000/mcp
# (map to a different host port locally; the CIM backend also uses 8000)
EXPOSE 8000
CMD ["python", "-m", "mcp_server.server"]
