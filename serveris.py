"""Palaiž lapu internetā (Render). Savā datorā pietiek ar: python app.py

Render pats iedod porta numuru vides mainīgajā PORT.
"""
import os

import uvicorn
from a2wsgi import WSGIMiddleware

from app import app as lapa

# Flask lapu ietin ASGI formā, lai tajā pašā serverī vēlāk varētu pievienot MCP.
serveris = WSGIMiddleware(lapa)

if __name__ == "__main__":
    uvicorn.run(serveris, host="0.0.0.0", port=int(os.environ.get("PORT", 8000)))
