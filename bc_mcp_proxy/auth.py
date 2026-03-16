from __future__ import annotations

from dataclasses import dataclass
import asyncio
import logging
from typing import Optional, Protocol

import msal

from .config import ProxyConfig


class TokenProvider(Protocol):
  async def get_token(self) -> str:
    """Return a fresh OAuth token for Business Central requests."""


@dataclass
class StaticTokenProvider:
  """Simple token provider that always returns the same bearer token."""

  token: str

  async def get_token(self) -> str:
    return self.token


class MsalClientCredentialsTokenProvider(TokenProvider):
  """Token provider using client credentials (daemon/service principal)."""

  def __init__(
      self,
      tenant_id: str,
      client_id: str,
      client_secret: str,
      scopes: list[str],
      logger: Optional[logging.Logger] = None,
  ) -> None:
    self._logger = logger or logging.getLogger(__name__)
    self._scopes = scopes
    authority = f"https://login.microsoftonline.com/{tenant_id}"
    self._app = msal.ConfidentialClientApplication(
        client_id=client_id,
        client_credential=client_secret,
        authority=authority,
    )
    self._lock = asyncio.Lock()

  async def get_token(self) -> str:
    async with self._lock:
      return await asyncio.to_thread(self._acquire_token)

  def _acquire_token(self) -> str:
    result = self._app.acquire_token_for_client(scopes=self._scopes)
    if result and "access_token" in result:
      self._logger.debug("Acquired token via client credentials")
      return result["access_token"]
    message = (result or {}).get("error_description", str(result))
    raise RuntimeError(f"Client credentials auth failed: {message}")


def create_token_provider(
    config: ProxyConfig,
    logger: Optional[logging.Logger] = None,
) -> TokenProvider:
  """Create an appropriate token provider based on the configuration."""
  if config.custom_auth_header:
    return StaticTokenProvider(token=config.custom_auth_header)

  scopes = [config.token_scope]
  return MsalClientCredentialsTokenProvider(
      tenant_id=_require_value(config.tenant_id, "TenantId"),
      client_id=_require_value(config.client_id, "ClientId"),
      client_secret=_require_value(config.client_secret, "ClientSecret"),
      scopes=scopes,
      logger=logger,
  )


def _require_value(value: Optional[str], name: str) -> str:
  if value:
    return value
  raise ValueError(f"{name} is required for client credentials authentication.")
