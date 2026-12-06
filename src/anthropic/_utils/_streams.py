from typing import Any
from typing_extensions import Iterator, AsyncIterator


class _LineBuffer:
    """Split a byte stream into lines across arbitrary chunk boundaries.

    A ``\\r`` ends a line immediately. If a ``\\n`` arrives in the next chunk,
    it is swallowed as the second half of a ``\\r\\n`` pair rather than reported
    as an extra empty line.
    """

    def __init__(self) -> None:
        self._buffer = b""
        self._scan_from = 0
        self._skip_lf = False

    def feed(self, chunk: bytes) -> list[bytes]:
        self._buffer += chunk

        if self._skip_lf:
            if self._buffer.startswith(b"\n"):
                self._buffer = self._buffer[1:]
                self._scan_from = 0
                self._skip_lf = False
            elif self._buffer:
                self._skip_lf = False
            else:
                return []

        lines: list[bytes] = []
        start = 0
        index = self._scan_from
        length = len(self._buffer)
        ended_with_cr = self._buffer.endswith(b"\r")

        while index < length:
            byte = self._buffer[index]
            if byte == 0x0A:  # \n
                lines.append(self._buffer[start:index])
                index += 1
                start = index
            elif byte == 0x0D:  # \r
                lines.append(self._buffer[start:index])
                if index + 1 < length and self._buffer[index + 1] == 0x0A:
                    index += 2
                else:
                    index += 1
                start = index
            else:
                index += 1

        self._buffer = self._buffer[start:]
        self._scan_from = len(self._buffer)
        self._skip_lf = ended_with_cr
        return lines

    def flush(self) -> list[bytes]:
        if not self._buffer:
            self._skip_lf = False
            return []

        line = self._buffer
        self._buffer = b""
        self._scan_from = 0
        self._skip_lf = False
        return [line]


def consume_sync_iterator(iterator: Iterator[Any]) -> None:
    for _ in iterator:
        ...


async def consume_async_iterator(iterator: AsyncIterator[Any]) -> None:
    async for _ in iterator:
        ...
