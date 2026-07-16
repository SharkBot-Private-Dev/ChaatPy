import aiohttp
import re
import json

from room import Room
from header import HEADER

COOKIE_TOKEN_RE = re.compile(r'[a-zA-Z0-9+/=]{88}')
TOKEN_RE = re.compile("[0-9a-f]{32}")

class Chaat:
    def __init__(self):
        self.session: aiohttp.ClientSession | None = None
        self.token: str = ""
        self.cookie_token: str = ""

    async def login(self):
        self.session = aiohttp.ClientSession()

        async with self.session.get('https://c.kuku.lu/', headers=HEADER) as page:
            data = await page.text()
            self.token = TOKEN_RE.search(data).group(0)

        return self.token
    
    def get_room(self, hash: str):
        return Room("OK", hash=hash, url=f"https://c.kuku.lu/{hash}", client=self)

    async def create_room(self):
        async with self.session.post('https://c.kuku.lu/api_server.php', headers=HEADER, data={
            'action': 'createRoom',
            'csrf_token_check': self.token,
        }) as api:
            return Room(**json.loads(await api.text()), client=self)
        
    async def close(self):
        await self.session.close()