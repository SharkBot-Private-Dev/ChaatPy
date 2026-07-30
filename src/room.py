from dataclasses import dataclass
import re
import json
from typing import TYPE_CHECKING, List, Union

import aiohttp

import base64
import uuid

from message import WebSockData, WebSockEmotion

if TYPE_CHECKING:
    from chaat import Chaat

from header import HEADER, HEADER_JOIN, HEADER_WS

@dataclass
class Room:
    result: str
    url: str
    hash: str

    client: "Chaat | None" = None

    userId: str = ""
    roomId: str = ""

    cookieToken: str = ""
    secWebSocketKey: str = base64.b64encode(uuid.uuid4().bytes).decode('utf-8')

    async def send(self, text: str = None, *, append: List[Union[dict, WebSockEmotion]] = None, emotion: str = None):
        if not self.client or not self.client.session:
            raise ValueError("Chaatのセッションが初期化されていません。")

        message = {"type":"chat", "msg": text}
        if append:
            message["append"] = append
        if emotion:
            message["emotion"] = emotion

        data = {
            'action': 'sendData',
            'hash': self.hash,
            'profile_name': '匿名まかろん',
            'profile_color': '#000000',
            'data': json.dumps(message),
            'csrf_token_check': self.client.token, 
        }

        async with self.client.session.post('https://c.kuku.lu/room.php', headers=HEADER, data=data) as resp:
            await resp.text()
            return 

    async def changeMyProfile(self, name: str = "", *, trip: str = "", color: str = "#000000"):
        if not self.client or not self.client.session:
            raise ValueError("Chaatのセッションが初期化されていません。")

        data = {
            'action': 'changeMyProfile',
            'hash': self.hash,
            'new_name': name,
            'new_trip': trip,
            'new_color': color,
            'csrf_token_check': self.client.token, 
        }

        async with self.client.session.post('https://c.kuku.lu/room.php', headers=HEADER, data=data) as resp:
            await resp.json()
            return 
        
    async def on_message(self, message: WebSockData):
        pass

    async def on_polling(self):
        pass

    async def on_ready(self):
        pass

    async def join(self):
        async with self.client.session.get(f'https://c.kuku.lu/{self.hash}', headers=HEADER_JOIN) as page:
            pattern = r"[a-zA-Z0-9+/=]{88}"
            self.cookieToken = re.findall(pattern, await page.text())[1]

        headers_ws = HEADER_WS
        headers_ws["Sec-WebSocket-Key"] = self.secWebSocketKey

        while True:
            try:
                async with self.client.session.ws_connect('wss://ws-c.kuku.lu:21001/', headers=headers_ws) as ws:
                    await ws.send_str('@' + json.dumps({
                        "type": "join",
                        "room": self.hash,
                        "cookie_token": self.cookieToken,
                        "name": "ああああ#1030"
                    }))

                    async for msg in ws:
                        if msg.type == aiohttp.WSMsgType.TEXT:
                            data = msg.data
                            if not data.startswith("@"):
                                continue

                            try:
                                m = json.loads(data[1:])
                            except Exception as e:
                                print(f"JSON decode error: {e}")
                                continue

                            t = m.get('type')
                            if not t:
                                continue

                            if t == "join_complete":
                                self.roomId = m.get('room')
                                self.userId = m.get('user')
                                await self.on_ready()

                            elif t == "polling":
                                if self.userId and self.userId == m.get('user'):
                                    await self.on_polling()
                                    await ws.send_str('@{"type":"polling"}')

                            elif t == "data":
                                await self.on_message(WebSockData(**m))

                        elif msg.type in (aiohttp.WSMsgType.CLOSED, aiohttp.WSMsgType.ERROR):
                            print("WebSocket disconnected, retrying...")
                            break 
            except aiohttp.ClientError as e:
                continue