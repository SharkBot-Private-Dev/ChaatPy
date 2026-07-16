import asyncio

import chaat
from message import WebSockData

client = chaat.Chaat()

async def on_message(message: WebSockData):
    print(message.data.msg)

async def main():
    token = await client.login()
    print(token)
    room = client.get_room("7h3pt8yv")
    print(room.url)
    room.on_message = on_message
    await room.join()
    res = await room.send("test")
    print(res)
    await client.close()

asyncio.run(main())