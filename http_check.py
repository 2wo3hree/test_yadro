"""Опрашивает httpstat.us случайными кодами из каждого класса 1xx-5xx.

Ответы 1xx/2xx/3xx логируются, на 4xx/5xx поднимается HttpStatusError.
"""

from __future__ import annotations

import json
import logging
import random
import sys
import time
from dataclasses import dataclass

from typing import Iterable

import requests

BASE_URL = "https://tools-httpstatus.pickup-services.com"
REQUEST_TIMEOUT = 10.0

STATUS_RANGES: dict[str, str] = {
    "1xx": "100-103",
    "2xx": "200-208,226",
    "3xx": "300-308",
    "4xx": "400-451,460,463,494-499",
    "5xx": "500-511,520-527,530,561",
}

logger = logging.getLogger("http_status_checker")


class HttpStatusError(Exception):
    def __init__(self, status_code: int, reason: str, body: str) -> None:
        self.status_code = status_code
        self.reason = reason
        self.body = body
        super().__init__(f"HTTP {status_code} {reason}".strip())


@dataclass
class _Style:
    reset:  str = ""
    dim:    str = ""
    bold:   str = ""
    green:  str = ""
    red:    str = ""
    yellow: str = ""
    cyan:   str = ""

    @classmethod
    def for_stream(cls, stream) -> "_Style":
        if not getattr(stream, "isatty", lambda: False)():
            return cls()
        return cls(
            reset="\033[0m",
            dim="\033[2m",
            bold="\033[1m",
            green="\033[32m",
            red="\033[31m",
            yellow="\033[33m",
            cyan="\033[36m",
        )


STYLE = _Style.for_stream(sys.stdout)


def fetch_random(status_range: str, *, timeout: float = REQUEST_TIMEOUT) -> requests.Response:
    url = f"{BASE_URL}/random/{status_range}"
    # allow_redirects=False, иначе 3xx превратятся в 200 после перехода.
    return requests.get(
        url,
        headers={"Accept": "application/json"},
        timeout=timeout,
        allow_redirects=False,
    )


def _clean_reason(reason: str | None) -> str:
    if not reason or reason.strip() in {"<none>", "None"}:
        return ""
    return reason.strip()


def _summarize_body(body: str, *, limit: int = 140) -> str:
    body = body.strip()
    if not body:
        return ""
    try:
        parsed = json.loads(body)
    except json.JSONDecodeError:
        return body if len(body) <= limit else body[: limit - 1] + "…"

    if isinstance(parsed, dict):
        for key in ("description", "title", "detail", "message"):
            value = parsed.get(key)
            if isinstance(value, str) and value:
                return value if len(value) <= limit else value[: limit - 1] + "…"
    rendered = json.dumps(parsed, ensure_ascii=False)
    return rendered if len(rendered) <= limit else rendered[: limit - 1] + "…"


def handle_response(response: requests.Response) -> None:
    status = response.status_code
    if status // 100 in (1, 2, 3):
        return
    raise HttpStatusError(status, response.reason or "", response.text)


def _print_request(index: int, total: int, path: str) -> None:
    label = f"{STYLE.bold}[{index}/{total}]{STYLE.reset}"
    logger.info("%s %sGET%s %s%s%s", label, STYLE.dim, STYLE.reset, STYLE.cyan, path, STYLE.reset)


def _print_outcome(icon_color: str, icon: str, line: str, *, detail: str = "") -> None:
    icon_block = f"{icon_color}{icon}{STYLE.reset}"
    logger.info("      %s %s", icon_block, line)
    if detail:
        logger.info("        %s└─ %s%s", STYLE.dim, detail, STYLE.reset)


def run(status_ranges: Iterable[str]) -> tuple[int, int, int]:
    ranges = list(status_ranges)
    total = len(ranges)
    ok = err = net = 0

    for index, status_range in enumerate(ranges, start=1):
        path = f"/random/{status_range}"
        _print_request(index, total, path)

        started = time.perf_counter()
        try:
            response = fetch_random(status_range)
            handle_response(response)
        except HttpStatusError as exc:
            elapsed = time.perf_counter() - started
            err += 1
            summary = _summarize_body(exc.body)
            line = (
                f"{exc.status_code} {_clean_reason(exc.reason)}".rstrip()
                + f"{STYLE.dim}  ·  {elapsed:.2f}s{STYLE.reset}"
            )
            _print_outcome(STYLE.red, "✖", line, detail=summary)
        except requests.RequestException as exc:
            elapsed = time.perf_counter() - started
            net += 1
            line = (
                f"сетевой сбой: {type(exc).__name__}"
                + f"{STYLE.dim}  ·  {elapsed:.2f}s{STYLE.reset}"
            )
            _print_outcome(STYLE.yellow, "!", line, detail=str(exc))
        else:
            elapsed = time.perf_counter() - started
            ok += 1
            line = (
                f"{response.status_code} {_clean_reason(response.reason)}".rstrip()
                + f"{STYLE.dim}  ·  {elapsed:.2f}s{STYLE.reset}"
            )
            _print_outcome(STYLE.green, "✓", line, detail=_summarize_body(response.text))

    return ok, err, net


def _print_summary(ok: int, err: int, net: int) -> None:
    bar = "─" * 60
    logger.info("%s%s%s", STYLE.dim, bar, STYLE.reset)
    logger.info(
        " Итог: %s%d OK%s  ·  %s%d ERR%s  ·  %s%d NET%s",
        STYLE.green, ok, STYLE.reset,
        STYLE.red, err, STYLE.reset,
        STYLE.yellow, net, STYLE.reset,
    )
    logger.info("%s%s%s", STYLE.dim, bar, STYLE.reset)


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")

    ranges = list(STATUS_RANGES.values())
    random.shuffle(ranges)
    ok, err, net = run(ranges)
    _print_summary(ok, err, net)


if __name__ == "__main__":
    main()
