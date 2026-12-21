
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Callable
import inspect
import duckdb
import polars as pl


@dataclass
class Tool:
    """ Tools that are called by the agent."""
    name: str
    description: str
    func: Callable[..., Any]
    schema: dict[str, Any]

    @classmethod
    def from_function(cls, func: Callable[..., Any], description: str | None = None) -> "Tool":
        name = func.__name__
        doc = description or (inspect.getdoc(func))
        sig = inspect.signature(func)
        type_hints = inspect.get_type_hints(func)

        properties = dict[str, Any] = {}
        required = list(str) = []

        for param_name, param in sig.parameters.items():
            param_type = type_hints.get(param_name, str)
            json_type = python_type_to_json_type(param_type)
            properties[param_name] = {
                "type": json_type,
                "description": f"Parameter '{param_name}'",
            }
            if param.default is inspect.Parameter.empty:
                required.append(param_name)

        schema = {
            "type": "function",
            "function": {
                "name": name,
                "description": doc,
                "parameters": {
                    "type": "object",
                    "properties": properties,
                    "required": required,
                },
            },
        }
        return cls(name=name, description=doc, func=func, schema=schema) 

# =================
# Tool registry

class ToolRegistry:
    def __init__(self) -> None:
        self._tools: dict[str, Tool] = {}

    def register(self, func: Callable[..., Any], descrtibption: str | None = None) -> Tool:
        tool = Tool.from_function(func, description=descrtibption)
        self._tools[tool.name] = tool
        return tool

    def get_schemas(self) -> list[dict[str, Any]]:
        return [tool.schema for tool in self._tools.values()]

    def execute(self, tool_name: str, arguments: dict[str, Any]) -> dict[str, Any]:
        if tool_name not in self._tools:
            return {
                "success": False,
                "error": f"Tool '{tool_name}' not found. Available tools: {list(self._tools.keys())}"
            }
        tool = self._tools[tool_name]
        try:
            sig = inspect.signature(tool.func)
            for param_name, param in sig.parameters.items():
                if param.default is inspect.Parameter.empty and param_name not in arguments:
                    return {
                        "success": False,
                        "error": f"Missing required argument '{param_name}' for tool '{tool_name}'"
                    }
            result = tool.func(**arguments)
            return {
                "success": True,
                "result": result
            }
        except TypeError as te:
            return {
                "success": False,
                "error": f"TypeError during execution of tool '{tool_name}': {str(te)}"
            }
        except Exception as e:
            return {
                "success": False,
                "error": f"Unexpected error during execution of tool '{tool_name}': {str(e)}"
            }

# Define tools 

def run_sql(query: str, db_connection: Any) -> Any:
    conn = duckdb.connect(database='db_connection')
    try: 
        df = conn.query(query).pl()
        return df
    except Exception as e:
        raise e
    finally:
        conn.close()


# Main program


def main() -> None:
    print("=" * 80)
    print("MetricSleuth Agent")
    print("=" * 80)

    #1 Tool Registry
    registry = ToolRegistry()
    registry.register(some_function, description="Description of some_function")