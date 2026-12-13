"""Herramientas MCP para operaciones habituales de Power BI."""

from mcp.server.fastmcp import FastMCP

from power_bi_mcp.client import PowerBIClient, PowerBIConfig

mcp = FastMCP("power-bi")
config = PowerBIConfig.from_env()
client = PowerBIClient(config)


def _workspace_path(workspace_id: str | None) -> str:
    resolved_id = workspace_id or config.workspace_id
    if not resolved_id:
        raise ValueError(
            "Indica workspace_id o configura POWER_BI_WORKSPACE_ID."
        )
    return f"groups/{resolved_id}"


@mcp.tool()
def list_workspaces() -> dict:
    """Lista los workspaces de Power BI accesibles para esta aplicación."""
    return client.request("GET", "groups")


@mcp.tool()
def list_reports(workspace_id: str | None = None) -> dict:
    """Lista los informes de un workspace. Acepta un workspace_id opcional."""
    return client.request("GET", f"{_workspace_path(workspace_id)}/reports")


@mcp.tool()
def list_datasets(workspace_id: str | None = None) -> dict:
    """Lista los modelos semánticos de un workspace."""
    return client.request("GET", f"{_workspace_path(workspace_id)}/datasets")


@mcp.tool()
def refresh_dataset(dataset_id: str, workspace_id: str | None = None) -> dict:
    """Solicita una actualización del modelo semántico indicado."""
    return client.request(
        "POST",
        f"{_workspace_path(workspace_id)}/datasets/{dataset_id}/refreshes",
        {"notifyOption": "NoNotification"},
    )


@mcp.tool()
def execute_dax_query(
    dataset_id: str, query: str, workspace_id: str | None = None
) -> dict:
    """Ejecuta una consulta DAX de solo lectura en un modelo semántico."""
    if not query.strip():
        raise ValueError("La consulta DAX no puede estar vacía.")
    return client.request(
        "POST",
        f"{_workspace_path(workspace_id)}/datasets/{dataset_id}/executeQueries",
        {
            "queries": [{"query": query}],
            "serializerSettings": {"includeNulls": True},
        },
    )


def main() -> None:
    mcp.run()
