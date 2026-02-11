#!/usr/bin/env python3
import asyncio
import json
import os
import sys

# 设置环境变量
os.environ["MICROBIT_DEMO_MODE"] = "true"

# 添加路径
sys.path.insert(0, os.path.dirname(__file__) + "/src")

from mcp_server.server import cli_main

async def test_server():
    # 创建子进程运行MCP服务器
    proc = await asyncio.create_subprocess_exec(
        sys.executable,
        "-c",
        "import sys; sys.path.insert(0, 'src'); from mcp_server.server import cli_main; cli_main()",
        cwd=os.path.dirname(__file__),
        stdin=asyncio.subprocess.PIPE,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
        env=os.environ
    )

    # 等待服务器启动
    await asyncio.sleep(2)

    # 发送初始化请求
    init_request = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "initialize",
        "params": {
            "protocolVersion": "2024-11-05",
            "capabilities": {"tools": {}},
            "clientInfo": {"name": "test", "version": "1.0"}
        }
    }

    proc.stdin.write(json.dumps(init_request).encode() + b"\n")
    await proc.stdin.drain()

    # 读取响应
    response = await proc.stdout.readline()
    print("Init response:", response.decode())

    # 发送list_tools请求
    list_tools_request = {
        "jsonrpc": "2.0",
        "id": 2,
        "method": "tools/list",
        "params": {}
    }

    proc.stdin.write(json.dumps(list_tools_request).encode() + b"\n")
    await proc.stdin.drain()

    # 读取响应
    response = await proc.stdout.readline()
    result = json.loads(response.decode())
    print("Tools response:", json.dumps(result, indent=2))

    # 关闭服务器
    proc.terminate()
    await proc.wait()

    return result.get("result", {}).get("tools", [])

if __name__ == "__main__":
    tools = asyncio.run(test_server())
    print(f"\n✅ 成功获取到 {len(tools)} 个工具")
    for i, tool in enumerate(tools, 1):
        print(f"   {i}. {tool.get('name')}: {tool.get('description', '')}")