import os

token_url = os.getenv('MCP_TOKEN_URL', 'https://api.mcp.es/token')
mcp_url = os.getenv('MCP_URL', 'https://api.mcp.es/TUC/GTFS_RT/gtfs-realtime-vehicle')
client_id = os.getenv('MCP_CLIENT_ID', 'changeme')
client_secret = os.getenv('MCP_CLIENT_SECRET', 'changeme')
