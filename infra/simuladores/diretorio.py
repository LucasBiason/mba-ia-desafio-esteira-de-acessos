"""Adapta o transporte do diretório oficial à rede privada do Compose."""

from mcp.server.transport_security import TransportSecuritySettings

from nimbus.diretorio_mcp import PORTA, mcp


def main() -> None:
    mcp.settings.host = "0.0.0.0"
    mcp.settings.transport_security = TransportSecuritySettings(
        enable_dns_rebinding_protection=True,
        allowed_hosts=[f"diretorio:{PORTA}", "127.0.0.1:*", "localhost:*"],
        allowed_origins=["http://127.0.0.1:*", "http://localhost:*"],
    )
    mcp.run(transport="streamable-http")


if __name__ == "__main__":
    main()
