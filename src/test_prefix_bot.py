import asyncio

from chaat import Chaat
from message import WebSockData
from room import Room

async def hello(room: Room, message: WebSockData):
    await room.send("こんにちは！")

PREFIX = "!"
COMMANDS = {
    "hello": hello
}

client = Chaat()
room = client.get_room("bu5cuxcf")

async def on_message(message: WebSockData):
    if not message.data.msg.startswith(PREFIX):
        return
    
    args = message.data.msg.removeprefix(PREFIX).split(" ")
    command_name = args[0]

    command = COMMANDS.get(command_name)
    if command:
        await command(room, message)
    else:
        await room.send("コマンドが見つからないよ！")

async def on_ready():
    print("起動しました。")

async def main():
    await client.login()

    await room.changeMyProfile("テストBot")
    await room.send("起動しました。\n!hello")

    room.on_message = on_message
    room.on_ready = on_ready

    try:
        await room.join()
    except Exception as e:
        print("ChaatException: ", e)

asyncio.run(main())