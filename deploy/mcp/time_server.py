"""HTTP transport for the official MCP time server; no invented dates or network data."""
import os
from mcp.server.fastmcp import FastMCP
from mcp_server_time.server import TimeServer
from starlette.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware

core = TimeServer()
mcp = FastMCP('Work Time MCP', host='0.0.0.0', port=8000, stateless_http=True, json_response=True)

@mcp.tool(description='读取指定 IANA 时区的真实当前时间，例如 Asia/Shanghai、Europe/London。解释今天、明天或会议时间前先查询。')
def get_current_time(timezone: str = 'Asia/Shanghai') -> dict:
    return core.get_current_time(timezone).model_dump()

@mcp.tool(description='换算今天的会议时间，time 为 HH:MM。此工具只换算今天；其他日期需明确日期及夏令时，不能套用今天结果。')
def convert_time(source_timezone: str, time: str, target_timezone: str) -> dict:
    return core.convert_time(source_timezone, time, target_timezone).model_dump()

app = mcp.streamable_http_app()
async def authorize(request, call_next):
    if request.url.path == '/health':
        return JSONResponse({'status':'ok'})
    expected = os.environ.get('WORK_TIME_MCP_TOKEN', '')
    if not expected or request.headers.get('authorization') != 'Bearer ' + expected:
        return JSONResponse({'error':'unauthorized'}, status_code=401)
    return await call_next(request)
app.add_middleware(BaseHTTPMiddleware, dispatch=authorize)

if __name__ == '__main__':
    import uvicorn
    uvicorn.run(app, host='0.0.0.0', port=8000)
