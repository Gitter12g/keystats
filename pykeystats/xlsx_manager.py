import os
import sys
from datetime import datetime, date, timedelta
from typing import List

from openpyxl import Workbook, load_workbook

from day_stats import DayStats, TopKeyEntry, HEADERS


def _top_key_col(i: int) -> int:
    """Column index for top key i (0-based) name."""
    return 4 + i * 3


def _top_key_cnt_col(i: int) -> int:
    """Column index for top key i (0-based) count."""
    return 5 + i * 3


def _top_key_freq_col(i: int) -> int:
    """Column index for top key i (0-based) frequency."""
    return 6 + i * 3


class XlsxManager:
    """Manages reading/writing keystat.xlsx using openpyxl."""

    def __init__(self, file_path: str = None):
        if file_path is None:
            # Default: same directory as the script/executable
            if getattr(sys, 'frozen', False):
                base = os.path.dirname(sys.executable)
            else:
                base = os.path.dirname(os.path.abspath(__file__))
            file_path = os.path.join(base, "keystat.xlsx")
        self._file_path = file_path

    @property
    def file_path(self) -> str:
        return self._file_path

    def save_day(self, stats: DayStats) -> bool:
        """Save a day's stats to the xlsx file."""
        try:
            sheet_name = DayStats.sheet_name(stats.date())

            # Open existing or create new workbook
            if os.path.exists(self._file_path):
                wb = load_workbook(self._file_path)
            else:
                wb = Workbook()
                # Remove default sheet
                if "Sheet" in wb.sheetnames:
                    del wb["Sheet"]

            # Get or create monthly sheet
            if sheet_name not in wb.sheetnames:
                ws = wb.create_sheet(sheet_name)
                # Write headers
                for i, header in enumerate(HEADERS):
                    ws.cell(row=1, column=i + 1, value=header)
            else:
                ws = wb[sheet_name]

            # Find existing date row or append new one
            target_row = -1
            row = 2
            while True:
                cell_val = ws.cell(row=row, column=1).value
                if cell_val is None:
                    break
                existing_date = self._parse_date(cell_val)
                if existing_date == stats.date():
                    target_row = row
                    break
                row += 1

            if target_row < 0:
                target_row = row

            # Write data
            ws.cell(row=target_row, column=1,
                    value=stats.dateTime.strftime("%Y-%m-%d %H:%M:%S"))
            ws.cell(row=target_row, column=2, value=stats.keyTotal)
            ws.cell(row=target_row, column=3, value=stats.keys)

            for i in range(10):
                if i < len(stats.topKeys):
                    ws.cell(row=target_row, column=_top_key_col(i),
                            value=stats.topKeys[i].name)
                    ws.cell(row=target_row, column=_top_key_cnt_col(i),
                            value=stats.topKeys[i].count)
                    ws.cell(row=target_row, column=_top_key_freq_col(i),
                            value=stats.topKeys[i].freq)
                else:
                    ws.cell(row=target_row, column=_top_key_col(i), value="")
                    ws.cell(row=target_row, column=_top_key_cnt_col(i), value=0)
                    ws.cell(row=target_row, column=_top_key_freq_col(i), value=0.0)

            ws.cell(row=target_row, column=34, value=stats.mouseTotal)
            ws.cell(row=target_row, column=35, value=stats.lCnt)
            ws.cell(row=target_row, column=36, value=stats.lFreq)
            ws.cell(row=target_row, column=37, value=stats.rCnt)
            ws.cell(row=target_row, column=38, value=stats.rFreq)
            ws.cell(row=target_row, column=39, value=stats.mCnt)
            ws.cell(row=target_row, column=40, value=stats.mFreq)

            wb.save(self._file_path)
            return True
        except Exception:
            return False

    def load_recent_days(self, days: int) -> List[DayStats]:
        """Load stats for the most recent N days."""
        result = []
        if not os.path.exists(self._file_path):
            return result

        try:
            wb = load_workbook(self._file_path, data_only=True)
        except Exception:
            return result

        cutoff = date.today() - timedelta(days=days - 1)

        for sheet_name in wb.sheetnames:
            ws = wb[sheet_name]
            row = 2
            while True:
                cell_val = ws.cell(row=row, column=1).value
                if cell_val is None:
                    break

                d = self._parse_date(cell_val)
                if d is None or d < cutoff:
                    row += 1
                    continue

                dt = cell_val
                if isinstance(dt, datetime):
                    pass
                elif isinstance(dt, date):
                    dt = datetime(dt.year, dt.month, dt.day)
                else:
                    dt_str = str(cell_val)
                    if " " in dt_str:
                        dt = datetime.strptime(dt_str, "%Y-%m-%d %H:%M:%S")
                    else:
                        dt = datetime(d.year, d.month, d.day)

                stats = DayStats()
                stats.dateTime = dt
                stats.keyTotal = self._read_int(ws, row, 2)
                stats.keys = self._read_int(ws, row, 3)

                for i in range(10):
                    name = self._read_str(ws, row, _top_key_col(i))
                    if name:
                        entry = TopKeyEntry()
                        entry.name = name
                        entry.count = self._read_int(ws, row, _top_key_cnt_col(i))
                        entry.freq = self._read_double(ws, row, _top_key_freq_col(i))
                        stats.topKeys.append(entry)

                stats.mouseTotal = self._read_int(ws, row, 34)
                stats.lCnt = self._read_int(ws, row, 35)
                stats.lFreq = self._read_double(ws, row, 36)
                stats.rCnt = self._read_int(ws, row, 37)
                stats.rFreq = self._read_double(ws, row, 38)
                stats.mCnt = self._read_int(ws, row, 39)
                stats.mFreq = self._read_double(ws, row, 40)

                result.append(stats)
                row += 1

        result.sort(key=lambda s: s.date())
        return result

    @staticmethod
    def _parse_date(val) -> date:
        """Parse a cell value into a date object."""
        if isinstance(val, datetime):
            return val.date()
        if isinstance(val, date):
            return val
        s = str(val).strip()
        if " " in s:
            try:
                return datetime.strptime(s, "%Y-%m-%d %H:%M:%S").date()
            except ValueError:
                pass
        try:
            return datetime.strptime(s, "%Y-%m-%d").date()
        except ValueError:
            return None

    @staticmethod
    def _read_int(ws, row: int, col: int) -> int:
        val = ws.cell(row=row, column=col).value
        if val is None:
            return 0
        if isinstance(val, float):
            return int(val)
        try:
            return int(val)
        except (ValueError, TypeError):
            return 0

    @staticmethod
    def _read_double(ws, row: int, col: int) -> float:
        val = ws.cell(row=row, column=col).value
        if val is None:
            return 0.0
        try:
            return float(val)
        except (ValueError, TypeError):
            return 0.0

    @staticmethod
    def _read_str(ws, row: int, col: int) -> str:
        val = ws.cell(row=row, column=col).value
        if val is None:
            return ""
        return str(val)
