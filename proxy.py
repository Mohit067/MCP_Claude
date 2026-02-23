from fastmcp.server import create_proxy

mcp = create_proxy(
    "http://127.0.0.1:8004/mcp",
    name="Laptop Status"
)

if __name__ == "__main__":
    mcp.run()