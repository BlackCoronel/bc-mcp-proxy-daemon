# bc-mcp-proxy-daemon

Fork de [mcp-proxy](https://github.com/nicobailey/mcp-proxy) con soporte para **OAuth2 Client Credentials** (client_id + client_secret).

Permite autenticar conexiones MCP contra servidores que requieren tokens OAuth2 obtenidos mediante el flujo client credentials grant.

## Instalación

```bash
pip install -e .
```

## Uso

Configurar mediante variables de entorno o argumentos CLI. Ver `pyproject.toml` para los entry points disponibles.
