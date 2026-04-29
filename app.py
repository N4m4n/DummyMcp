#!/usr/bin/env python3
"""
Production-ready HTTP MCP Server
Deployable to any cloud platform with a URL
"""

import asyncio
import json
import urllib.request
import urllib.error
from typing import Any, Dict, Optional
from datetime import datetime

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse, HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

app = FastAPI(
    title="Simple MCP HTTP Server",
    description="Production-ready MCP server with weather and facts APIs",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Enable CORS for all origins
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ============================================================================
# API Tool Functions
# ============================================================================

async def get_weather_data(city: str, format_type: str = "text") -> str:
    """Fetch weather data from wttr.in API."""
    if format_type == "json":
        url = f"https://wttr.in/{city}?format=j1"
    else:
        url = f"https://wttr.in/{city}?format=%l:+%C+%t+%w+%h+%p"
    
    try:
        with urllib.request.urlopen(url, timeout=10) as response:
            data = response.read().decode('utf-8')
            
            if format_type == "json":
                weather_data = json.loads(data)
                current = weather_data['current_condition'][0]
                
                result = f"""Weather for {city}:
Temperature: {current['temp_C']}°C ({current['temp_F']}°F)
Condition: {current['weatherDesc'][0]['value']}
Feels Like: {current['FeelsLikeC']}°C ({current['FeelsLikeF']}°F)
Humidity: {current['humidity']}%
Wind: {current['windspeedKmph']} km/h {current['winddir16Point']}
Pressure: {current['pressure']} mb
Visibility: {current['visibility']} km
UV Index: {current['uvIndex']}
"""
                return result
            else:
                return f"Weather: {data}"
                
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching weather: {str(e)}")


async def get_random_fact_data(language: str = "en") -> str:
    """Fetch a random fact from useless facts API."""
    url = f"https://uselessfacts.jsph.pl/api/v2/facts/random?language={language}"
    
    try:
        with urllib.request.urlopen(url, timeout=10) as response:
            data = response.read().decode('utf-8')
            fact_data = json.loads(data)
            
            fact = fact_data.get('text', 'No fact available')
            source = fact_data.get('source', 'Unknown')
            
            result = f"""Random Fact:
{fact}

Source: {source}
Language: {language.upper()}
"""
            return result
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching fact: {str(e)}")


# ============================================================================
# HTTP Endpoints
# ============================================================================

@app.get("/", response_class=HTMLResponse)
async def root():
    """Root endpoint with HTML interface."""
    html_content = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Simple MCP HTTP Server</title>
        <style>
            body { font-family: Arial, sans-serif; max-width: 800px; margin: 50px auto; padding: 20px; }
            h1 { color: #333; }
            .endpoint { background: #f4f4f4; padding: 15px; margin: 10px 0; border-radius: 5px; }
            .endpoint h3 { margin-top: 0; color: #0066cc; }
            code { background: #e8e8e8; padding: 2px 6px; border-radius: 3px; }
            a { color: #0066cc; text-decoration: none; }
            a:hover { text-decoration: underline; }
            .status { color: #00aa00; font-weight: bold; }
        </style>
    </head>
    <body>
        <h1>🚀 Simple MCP HTTP Server</h1>
        <p class="status">✅ Server is running</p>
        
        <h2>📡 Available Endpoints</h2>
        
        <div class="endpoint">
            <h3>GET /weather/{city}</h3>
            <p>Get current weather for any city</p>
            <p><strong>Example:</strong> <a href="/weather/London">/weather/London</a></p>
            <p><strong>Parameters:</strong> <code>format=text</code> or <code>format=json</code></p>
        </div>
        
        <div class="endpoint">
            <h3>GET /fact</h3>
            <p>Get a random interesting fact</p>
            <p><strong>Example:</strong> <a href="/fact">/fact</a></p>
            <p><strong>Parameters:</strong> <code>language=en</code> or <code>language=de</code></p>
        </div>
        
        <div class="endpoint">
            <h3>GET /health</h3>
            <p>Health check endpoint</p>
            <p><strong>Example:</strong> <a href="/health">/health</a></p>
        </div>
        
        <div class="endpoint">
            <h3>GET /tools</h3>
            <p>List all available MCP tools</p>
            <p><strong>Example:</strong> <a href="/tools">/tools</a></p>
        </div>
        
        <h2>📚 Documentation</h2>
        <p>
            <a href="/docs">Interactive API Docs (Swagger)</a> |
            <a href="/redoc">ReDoc Documentation</a>
        </p>
        
        <h2>🧪 Quick Test</h2>
        <pre>
curl {base_url}/weather/Tokyo
curl {base_url}/fact
curl {base_url}/health
        </pre>
    </body>
    </html>
    """
    return html_content.replace("{base_url}", "http://localhost:8080")


@app.get("/health")
async def health():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "version": "1.0.0"
    }


@app.get("/tools")
async def list_tools():
    """List available MCP tools."""
    return {
        "tools": [
            {
                "name": "get_weather",
                "description": "Get current weather for any city",
                "endpoint": "/weather/{city}",
                "parameters": {
                    "city": "City name (required)",
                    "format": "text or json (optional, default: text)"
                },
                "example": "/weather/London?format=json"
            },
            {
                "name": "get_random_fact",
                "description": "Get a random interesting fact",
                "endpoint": "/fact",
                "parameters": {
                    "language": "en or de (optional, default: en)"
                },
                "example": "/fact?language=en"
            }
        ]
    }


@app.get("/weather/{city}")
async def get_weather(city: str, format: str = "text"):
    """
    Get weather for a city.
    
    - **city**: City name (e.g., "London", "Tokyo", "New York")
    - **format**: Response format - "text" or "json" (default: "text")
    """
    try:
        result = await get_weather_data(city, format)
        return {
            "success": True,
            "city": city,
            "format": format,
            "data": result,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/fact")
async def get_fact(language: str = "en"):
    """
    Get a random fact.
    
    - **language**: Language code - "en" (English) or "de" (German) (default: "en")
    """
    try:
        result = await get_random_fact_data(language)
        return {
            "success": True,
            "language": language,
            "data": result,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/mcp")
async def mcp_endpoint(request: Request):
    """
    MCP protocol endpoint for JSON-RPC 2.0 requests.
    Supports standard MCP methods: initialize, tools/list, tools/call
    """
    try:
        body = await request.json()
        method = body.get("method")
        request_id = body.get("id", 1)
        params = body.get("params", {})
        
        if method == "initialize":
            return {
                "jsonrpc": "2.0",
                "id": request_id,
                "result": {
                    "protocolVersion": "2024-11-05",
                    "capabilities": {"tools": {}},
                    "serverInfo": {
                        "name": "simple-mcp-http-server",
                        "version": "1.0.0"
                    }
                }
            }
        
        elif method == "tools/list":
            return {
                "jsonrpc": "2.0",
                "id": request_id,
                "result": {
                    "tools": [
                        {
                            "name": "get_weather",
                            "description": "Get weather for any city",
                            "inputSchema": {
                                "type": "object",
                                "properties": {
                                    "city": {"type": "string"},
                                    "format": {"type": "string", "enum": ["text", "json"]}
                                },
                                "required": ["city"]
                            }
                        },
                        {
                            "name": "get_random_fact",
                            "description": "Get random fact",
                            "inputSchema": {
                                "type": "object",
                                "properties": {
                                    "language": {"type": "string", "enum": ["en", "de"]}
                                }
                            }
                        }
                    ]
                }
            }
        
        elif method == "tools/call":
            tool_name = params.get("name")
            arguments = params.get("arguments", {})
            
            if tool_name == "get_weather":
                result = await get_weather_data(
                    arguments.get("city"),
                    arguments.get("format", "text")
                )
            elif tool_name == "get_random_fact":
                result = await get_random_fact_data(
                    arguments.get("language", "en")
                )
            else:
                return {
                    "jsonrpc": "2.0",
                    "id": request_id,
                    "error": {"code": -32601, "message": f"Unknown tool: {tool_name}"}
                }
            
            return {
                "jsonrpc": "2.0",
                "id": request_id,
                "result": {
                    "content": [{"type": "text", "text": result}],
                    "isError": False
                }
            }
        
        else:
            return {
                "jsonrpc": "2.0",
                "id": request_id,
                "error": {"code": -32601, "message": f"Method not found: {method}"}
            }
            
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={
                "jsonrpc": "2.0",
                "error": {"code": -32000, "message": str(e)}
            }
        )


# ============================================================================
# Server Startup
# ============================================================================

def main():
    """Run the HTTP server."""
    import os
    
    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", 8080))
    
    print("\n" + "="*70)
    print("🚀 Simple MCP HTTP Server - Production Mode")
    print("="*70)
    print(f"📡 Server URL: http://{host}:{port}")
    print(f"📚 API Docs: http://{host}:{port}/docs")
    print(f"🏥 Health: http://{host}:{port}/health")
    print("\n🔧 Quick test:")
    print(f"   curl http://{host}:{port}/weather/London")
    print(f"   curl http://{host}:{port}/fact")
    print("="*70 + "\n")
    
    uvicorn.run(
        app,
        host=host,
        port=port,
        log_level="info"
    )


if __name__ == "__main__":
    main()

