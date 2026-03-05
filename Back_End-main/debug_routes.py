"""
debug_routes.py — run this to verify all FastAPI routes are registered
Usage: python debug_routes.py
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.main import app

print("\n=== Registered Routes ===")
for route in app.routes:
    if hasattr(route, "methods"):
        print(f"  {list(route.methods)} {route.path}")

print("\n=== Testing analyze-image route ===")
found = any(
    getattr(r, "path", "") == "/api/analyze-image"
    for r in app.routes
)
print("  /api/analyze-image found:", found)
print()
