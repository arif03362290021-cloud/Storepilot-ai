from app.main import app as fastapi_app

async def app(scope, receive, send):
    if scope["type"] == "http":
        path = scope.get("path", "")
        if path.startswith("/api/index.py"):
            new_path = path[len("/api/index.py"):] or "/"
            scope["path"] = new_path
            scope["raw_path"] = new_path.encode()
    await fastapi_app(scope, receive, send)