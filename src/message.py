from dataclasses import dataclass
from typing import TYPE_CHECKING, Union

if TYPE_CHECKING:
    from chaat import Chaat

from header import HEADER

@dataclass
class WebSockDataMessage:
    date: str
    msg: str
    name: str
    type: str
    userid: str

@dataclass
class WebSockData:
    data: Union[WebSockDataMessage, dict]
    num: str
    type: str

    def __post_init__(self):
        if isinstance(self.data, dict):
            self.data = WebSockDataMessage(**self.data)