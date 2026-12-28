"""Swangla API package preserving Dictionary facade and adding Research Portal."""

from .app import PortalApp
from .facade import Dictionary
from .portal import render_portal_html
from .server import create_server, run_server

__all__ = ["Dictionary", "PortalApp", "create_server", "render_portal_html", "run_server"]
