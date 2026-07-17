from dataclasses import dataclass
from typing import TYPE_CHECKING, Union, List

if TYPE_CHECKING:
    from chaat import Chaat

from header import HEADER

@dataclass
class WebSockEmotion:
    type: str = "emotion"
    url: str = ""

@dataclass
class WebSockDataMessage:
    date: str
    msg: str
    name: str
    type: str
    userid: str
    emotion: str = None
    append: List[Union[dict, WebSockEmotion]] = None

    def __post_init__(self):
        if isinstance(self.append, list):
            for i, append in enumerate(self.append):
                self.append[i] = WebSockEmotion(**append)

@dataclass
class WebSockData:
    data: Union[WebSockDataMessage, dict]
    num: str
    type: str

    def __post_init__(self):
        if isinstance(self.data, dict):
            self.data = WebSockDataMessage(**self.data)