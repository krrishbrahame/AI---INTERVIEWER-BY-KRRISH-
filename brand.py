"""Shared brand asset helpers."""

from base64 import b64encode
from pathlib import Path


LOGO_PATH = Path(__file__).with_name("assets").joinpath("logo.svg")
PRIYA_AVATAR_PATH = Path(__file__).with_name("assets").joinpath("priya-avatar.svg")


def logo_data_uri() -> str:
    encoded = b64encode(LOGO_PATH.read_bytes()).decode("ascii")
    return f"data:image/svg+xml;base64,{encoded}"


def logo_markup(class_name: str = "brand-mark") -> str:
    return (
        f'<span class="{class_name}" aria-hidden="true">'
        f'<img src="{logo_data_uri()}" alt="AI Interviewer logo">'
        "</span>"
    )
