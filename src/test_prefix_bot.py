import asyncio
import random
import json

from chaat import Chaat
from message import WebSockData
from room import Room

SAVEDATAS = {
    "levels": {
        "xp": {},
        "level": {},
        "nextlevelxp": {}
    }
}
BOT_NAME = "テストBot"

try:
    with open("savedata.json", mode="r") as f:
        SAVEDATAS = json.load(f)
except:
    print("セーブデータがありません。")

async def help(room: Room, message: WebSockData):
    await room.send("""===ヘルププラグイン===
!help
===挨拶プラグイン===
!hello
===レベルプラグイン===
!rank
===テストプラグイン===
!stamp
""")

async def stamp(room: Room, message: WebSockData):
    await room.send(emotion="0e3459bd39a845c455148479bd418b00", append=[
		{
			"type": "emotion",
			"url": "https://cdn.discordapp.com/avatars/1322100616369147924/ea2f4e3e91a7ed3e096567b34c070600.png"
		}
	])

async def hello(room: Room, message: WebSockData):
    await room.send("こんにちは！")

async def rank(room: Room, message: WebSockData):
    xp = SAVEDATAS["levels"]["xp"].get(message.data.userid, 0)
    level = SAVEDATAS["levels"]["level"].get(message.data.userid, 0)
    await room.send(f"{level}レベル ({xp}xp)")

PREFIX = "!"
COMMANDS = {
    "help": help,
    "hello": hello,
    "stamp": stamp,
    "rank": rank
}

client = Chaat()
room = client.get_room("bu5cuxcf")

async def on_message(message: WebSockData):
    if message.data.name.split("#")[0] == BOT_NAME:
        return
    
    # レベル
    xp = SAVEDATAS["levels"]["xp"].get(message.data.userid)
    level = SAVEDATAS["levels"]["level"].get(message.data.userid, 0)
    if not xp:
        SAVEDATAS["levels"]["xp"][message.data.userid] = random.randint(1, 3)
    else:
        SAVEDATAS["levels"]["xp"][message.data.userid] += random.randint(1, 3)

        xp = SAVEDATAS["levels"]["xp"].get(message.data.userid)
        nextlevelxp = SAVEDATAS["levels"]["nextlevelxp"].get(message.data.userid, 5)
        if nextlevelxp <= xp:
            SAVEDATAS["levels"]["level"][message.data.userid] = level + 1
            nextlevelxp += (level + 1) * 5
            SAVEDATAS["levels"]["nextlevelxp"][message.data.userid] = nextlevelxp
            await room.send(f"レベルが{level + 1}にアップしたよ！")

    if not message.data.msg:
        return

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

    await room.changeMyProfile(BOT_NAME)
    await room.send("起動しました。\n!helpですべてのコマンドを確認できます。")

    room.on_message = on_message
    room.on_ready = on_ready

    try:
        await room.join()
    except Exception as e:
        with open("savedata.json", mode="w") as f:
            f.write(json.dumps(SAVEDATAS))
        print("ChaatException: ", e)

try:
    asyncio.run(main())
except KeyboardInterrupt:
    with open("savedata.json", mode="w") as f:
        f.write(json.dumps(SAVEDATAS))