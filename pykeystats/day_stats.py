from dataclasses import dataclass, field
from datetime import datetime, date
from typing import List


@dataclass
class TopKeyEntry:
    name: str = ""
    count: int = 0
    freq: float = 0.0


@dataclass
class DayStats:
    dateTime: datetime = None
    keyTotal: int = 0
    keys: int = 0
    topKeys: List[TopKeyEntry] = field(default_factory=list)
    mouseTotal: int = 0
    lCnt: int = 0
    lFreq: float = 0.0
    rCnt: int = 0
    rFreq: float = 0.0
    mCnt: int = 0
    mFreq: float = 0.0

    def __post_init__(self):
        if self.dateTime is None:
            self.dateTime = datetime.now()

    def date(self) -> date:
        return self.dateTime.date()

    @staticmethod
    def sheet_name(d: date) -> str:
        return d.strftime("%Y-%m")


HEADERS = [
    "Date", "KeyTotal", "Keys",
    "Top1", "Top1Cnt", "Top1Freq",
    "Top2", "Top2Cnt", "Top2Freq",
    "Top3", "Top3Cnt", "Top3Freq",
    "Top4", "Top4Cnt", "Top4Freq",
    "Top5", "Top5Cnt", "Top5Freq",
    "Top6", "Top6Cnt", "Top6Freq",
    "Top7", "Top7Cnt", "Top7Freq",
    "Top8", "Top8Cnt", "Top8Freq",
    "Top9", "Top9Cnt", "Top9Freq",
    "Top10", "Top10Cnt", "Top10Freq",
    "MouseTotal", "LCnt", "LFreq", "RCnt", "RFreq", "MCnt", "MFreq"
]
