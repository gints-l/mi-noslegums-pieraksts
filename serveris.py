"""Palaiž lapu un MCP serveri internetā (Render).

/mcp       → MCP serveris (mcp_serveris.py)
viss cits  → Flask lapa (app.py)

Render pats iedod porta numuru vides mainīgajā PORT.
"""
import os

import uvicorn
from a2wsgi import WSGIMiddleware
from mcp.server.transport_security import TransportSecuritySettings

from app import app as lapa
from mcp_serveris import mcp

serveris = mcp.streamable_http_app(
    streamable_http_path="/mcp",
    stateless_http=True,  # katrs pieprasījums ir neatkarīgs, tāpēc pārstartēšana netraucē
    json_response=True,
    # Šī aizsardzība domāta serveriem, kas strādā tikai savā datorā, un tā noraidītu
    # Render adresi. Mūsu serveris ir publisks un datus tikai lasa.
    transport_security=TransportSecuritySettings(enable_dns_rebinding_protection=False),
)
serveris.mount("/", WSGIMiddleware(lapa))

if __name__ == "__main__":
    uvicorn.run(serveris, host="0.0.0.0", port=int(os.environ.get("PORT", 8000)))
