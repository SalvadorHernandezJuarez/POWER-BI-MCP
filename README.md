# Power BI MCP

Servidor MCP para conectar asistentes de IA con Power BI y automatizar tareas de consulta y mantenimiento.

## Funciones iniciales

- Listar workspaces disponibles.
- Listar informes y modelos semánticos de un workspace.
- Solicitar la actualización de un modelo semántico.
- Ejecutar una consulta DAX sobre un modelo semántico.

## Requisitos

- Python 3.10 o superior.
- Una aplicación registrada en Microsoft Entra ID con acceso a la API de Power BI.
- Permitir que la identidad de la aplicación acceda al workspace de destino. La configuración de tenant puede requerir habilitar el uso de service principals en el portal de administración de Power BI.

## Configuración

Instala el proyecto y sus dependencias:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e .
```

Define estas variables de entorno antes de iniciar el servidor:

| Variable | Obligatoria | Descripción |
| --- | --- | --- |
| `POWER_BI_TENANT_ID` | Sí | ID del tenant de Microsoft Entra. |
| `POWER_BI_CLIENT_ID` | Sí | ID de aplicación (cliente). |
| `POWER_BI_CLIENT_SECRET` | Sí | Secreto de la aplicación. |
| `POWER_BI_WORKSPACE_ID` | No | Workspace predeterminado; se puede indicar otro al llamar una herramienta. |

No guardes secretos en el repositorio. Configura las variables en el entorno donde se ejecute el servidor o en la configuración segura de tu cliente MCP.

## Ejecución

```powershell
power-bi-mcp
```

El servidor usa el transporte **stdio** de MCP. Ejemplo de configuración para un cliente MCP que permita ejecutar comandos locales:

```json
{
  "mcpServers": {
    "power-bi": {
      "command": "C:\\ruta\\al\\proyecto\\.venv\\Scripts\\power-bi-mcp.exe",
      "env": {
        "POWER_BI_TENANT_ID": "tu-tenant-id",
        "POWER_BI_CLIENT_ID": "tu-client-id",
        "POWER_BI_CLIENT_SECRET": "configura-el-secreto-aqui",
        "POWER_BI_WORKSPACE_ID": "opcional-workspace-id"
      }
    }
  }
}
```

## Herramientas MCP

- `list_workspaces`: lista los workspaces accesibles a la aplicación.
- `list_reports`: lista informes en un workspace.
- `list_datasets`: lista modelos semánticos en un workspace.
- `refresh_dataset`: solicita una actualización del modelo semántico.
- `execute_dax_query`: ejecuta DAX y devuelve las tablas del resultado.

Las herramientas de informes, modelos y consultas aceptan un `workspace_id` opcional. Si no se proporciona, se usa `POWER_BI_WORKSPACE_ID`. La consulta DAX debe ser de solo lectura y la identidad debe tener los permisos necesarios. Microsoft aplica límites y requisitos de licencia a las API de consulta y actualización.

## Desarrollo y pruebas

```powershell
python -m unittest discover -s tests -v
```
