"""Vercel/FastAPI entrypoint for the Revit2Etabs geometry service."""

from src.api.src.server import app

__all__ = ["app"]
