import asyncio
import hashlib
import base64
import ssl
import os

SSH_HOST = "127.0.0.1"
SSH_PORT = 22
HTTP_PORT = 80
HTTPS_PORT = 443
WS_MAGIC = "258EAFA5-E914-47DA-95CA-C5AB0DC85B11"

def make_101_response(key: str) -> bytes:
    accept = base64.b64encode(
        hashlib.sha1((key + WS_MAGIC).encode()).digest()
    ).decode()
    # Red Bold 101 and Luminous Green Makeli
    status_text = "<b><font color='#FF0000'>101</font> <font color='#00FF00'>Makeli</font></b>"
    return (
        f"HTTP/1.1 101 {status_text}\r\n"
        "Upgrade: websocket\r\n"
        "Connection: Upgrade\r\n"
        f"Sec-WebSocket-Accept: {accept}\r\n"
        "\r\n"
    ).encode()

async def pipe(reader, writer):
    try:
        while True:
            data = await reader.read(4096)
            if not data: break
            writer.write(data); await writer.drain()
    except: pass
    finally:
        try: writer.close()
        except: pass

async def handle(client_reader, client_writer):
    try:
        raw = b""
        while b"\r\n\r\n" not in raw:
            chunk = await asyncio.wait_for(client_reader.read(4096), timeout=5)
            if not chunk: break
            raw += chunk
    except:
        client_writer.close(); return

    header_block = raw.split(b"\r\n\r\n")[0].decode(errors="replace")
    headers = {line.split(":")[0].strip().lower(): line.split(":")[1].strip() 
               for line in header_block.split("\r\n")[1:] if ":" in line}

    if headers.get("upgrade", "").lower() != "websocket":
        client_writer.write(b"HTTP/1.1 200 OK\r\nContent-Length: 2\r\n\r\nOK")
        await client_writer.drain(); client_writer.close(); return

    ws_key = headers.get("sec-websocket-key", base64.b64encode(b"makeli").decode())
    client_writer.write(make_101_response(ws_key))
    await client_writer.drain()

    try:
        ssh_reader, ssh_writer = await asyncio.open_connection(SSH_HOST, SSH_PORT)
        await asyncio.gather(pipe(client_reader, ssh_writer), pipe(ssh_reader, client_writer))
    except:
        client_writer.close()

async def main():
    cert = "/etc/ssh-ws/cert.pem"; key = "/etc/ssh-ws/key.pem"
    ssl_ctx = None
    if os.path.exists(cert) and os.path.exists(key):
        ssl_ctx = ssl.create_default_context(ssl.Purpose.CLIENT_AUTH)
        ssl_ctx.load_cert_chain(certfile=cert, keyfile=key)

    server80 = await asyncio.start_server(handle, "0.0.0.0", HTTP_PORT)
    if ssl_ctx:
        server443 = await asyncio.start_server(handle, "0.0.0.0", HTTPS_PORT, ssl=ssl_ctx)
        await asyncio.gather(server80.serve_forever(), server443.serve_forever())
    else:
        await server80.serve_forever()

if __name__ == "__main__":
    try:
        import uvloop
        asyncio.set_event_loop_policy(uvloop.EventLoopPolicy())
    except: pass
    asyncio.run(main())
