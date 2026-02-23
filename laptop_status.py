from fastmcp import FastMCP
import psutil
import platform
import shutil

mcp = FastMCP("System Monitor")

@mcp.tool()
def get_battery():
    """Returns battery percentage and charging status."""
    battery = psutil.sensors_battery()
    if battery:
        return {
            "percent": battery.percent,
            "charging": battery.power_plugged
        }
    return {"error": "Battery information not available"}

@mcp.tool()
def get_ram():
    """Returns RAM usage details."""
    ram = psutil.virtual_memory()
    return {
        "total_gb": round(ram.total / (1024**3), 2),
        "used_gb": round(ram.used / (1024**3), 2),
        "percent_used": ram.percent
    }

@mcp.tool()
def get_disk():
    """Returns disk usage."""
    disk = shutil.disk_usage("/")
    return {
        "total_gb": round(disk.total / (1024**3), 2),
        "used_gb": round(disk.used / (1024**3), 2),
        "free_gb": round(disk.free / (1024**3), 2),
    }

@mcp.tool()
def get_cpu():
    """Returns CPU usage percentage."""
    return {
        "cpu_percent": psutil.cpu_percent(interval=1)
    }

@mcp.tool()
def get_system_info():
    """Returns OS and system info."""
    return {
        "system": platform.system(),
        "node": platform.node(),
        "release": platform.release(),
        "processor": platform.processor()
    }

def main():
    # Initialize and run the server
    mcp.run(transport="http", port=8004)


if __name__ == "__main__":
    main()