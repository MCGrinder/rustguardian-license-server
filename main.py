from datetime import datetime
from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI(title="RustGuardian License API")

licenses = {
    "RG-TEST-1234": {
        "status": "active",
        "server_limit": 1,
        "bound_servers": [],
        "expires_at": "2026-12-31"
    }
}

class LicenseCheck(BaseModel):
    license_key: str
    server_id: str
    app_version: str | None = None

@app.get("/")
def root():
    return {"ok": True, "service": "RustGuardian License API"}

@app.get("/health")
def health():
    return {"ok": True}

@app.post("/validate-license")
def validate_license(data: LicenseCheck):
    lic = licenses.get(data.license_key)

    if not lic:
        return {"valid": False, "message": "License not found"}

    if lic["status"] != "active":
        return {"valid": False, "message": "License inactive"}

    if datetime.fromisoformat(lic["expires_at"]) < datetime.now():
        return {"valid": False, "message": "License expired"}

    if data.server_id not in lic["bound_servers"]:
        if len(lic["bound_servers"]) >= lic["server_limit"]:
            return {"valid": False, "message": "Server limit reached"}
        lic["bound_servers"].append(data.server_id)

    return {
        "valid": True,
        "message": "License active",
        "server_limit": lic["server_limit"],
        "bound_servers": lic["bound_servers"],
        "expires_at": lic["expires_at"]
    }
