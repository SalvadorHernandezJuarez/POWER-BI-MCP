"""Cliente mínimo para la API REST de Power BI."""

from __future__ import annotations

import json
import os
from dataclasses import dataclass
from typing import Callable
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

API_ROOT = "https://api.powerbi.com/v1.0/myorg"
POWER_BI_SCOPE = "https://analysis.windows.net/powerbi/api/.default"


@dataclass(frozen=True)
class PowerBIConfig:
    tenant_id: str
    client_id: str
    client_secret: str
    workspace_id: str | None = None

    @classmethod
    def from_env(cls) -> PowerBIConfig:
        required = {
            "POWER_BI_TENANT_ID": os.getenv("POWER_BI_TENANT_ID"),
            "POWER_BI_CLIENT_ID": os.getenv("POWER_BI_CLIENT_ID"),
            "POWER_BI_CLIENT_SECRET": os.getenv("POWER_BI_CLIENT_SECRET"),
        }
        missing = [name for name, value in required.items() if not value]
        if missing:
            raise ValueError(
                "Faltan variables de entorno obligatorias: " + ", ".join(missing)
            )
        return cls(
            tenant_id=required["POWER_BI_TENANT_ID"] or "",
            client_id=required["POWER_BI_CLIENT_ID"] or "",
            client_secret=required["POWER_BI_CLIENT_SECRET"] or "",
            workspace_id=os.getenv("POWER_BI_WORKSPACE_ID") or None,
        )


class PowerBIAPIError(RuntimeError):
    """Error devuelto por la API REST de Power BI."""

    def __init__(self, status: int, detail: str):
        self.status = status
        self.detail = detail
        super().__init__(f"Power BI API respondió {status}: {detail}")


def _create_token_provider(config: PowerBIConfig) -> Callable[[], str]:
    try:
        import msal
    except ImportError as exc:
        raise RuntimeError(
            "No se encontró MSAL. Instala las dependencias con `python -m pip install -e .`."
        ) from exc

    app: msal.ConfidentialClientApplication | None = None

    def acquire_token() -> str:
        nonlocal app
        if app is None:
            app = msal.ConfidentialClientApplication(
                config.client_id,
                authority=f"https://login.microsoftonline.com/{config.tenant_id}",
                client_credential=config.client_secret,
            )
        result = app.acquire_token_for_client(scopes=[POWER_BI_SCOPE])
        access_token = result.get("access_token")
        if not access_token:
            detail = result.get("error_description") or result.get("error") or "sin detalle"
            raise RuntimeError(
                f"No se pudo obtener un token de Microsoft Entra: {detail}"
            )
        return access_token

    return acquire_token


def _send_request(request: Request) -> bytes:
    with urlopen(request, timeout=30) as response:
        return response.read()


class PowerBIClient:
    def __init__(
        self,
        config: PowerBIConfig,
        token_provider: Callable[[], str] | None = None,
        requester: Callable[[Request], bytes] = _send_request,
    ):
        self.config = config
        self._token_provider = token_provider or _create_token_provider(config)
        self._requester = requester

    def request(self, method: str, path: str, body: dict | None = None) -> dict:
        payload = json.dumps(body).encode("utf-8") if body is not None else None
        request = Request(
            f"{API_ROOT}/{path.lstrip('/')}",
            data=payload,
            method=method,
            headers={
                "Authorization": f"Bearer {self._token_provider()}",
                "Content-Type": "application/json",
                "Accept": "application/json",
            },
        )
        try:
            response_body = self._requester(request)
        except HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")
            raise PowerBIAPIError(exc.code, detail or exc.reason) from exc
        except URLError as exc:
            raise RuntimeError(f"No se pudo conectar con Power BI: {exc.reason}") from exc

        if not response_body:
            return {}
        return json.loads(response_body.decode("utf-8"))
