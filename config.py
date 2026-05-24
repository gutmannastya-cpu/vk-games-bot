import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Settings:
    token: str
    group_id: int


def load_settings() -> Settings:
    token = os.getenv("VK_GROUP_TOKEN", "").strip()
    group_id_raw = os.getenv("VK_GROUP_ID", "").strip()

    if not token:
        raise ValueError("Укажите VK_GROUP_TOKEN в файле .env")
    if not group_id_raw.isdigit():
        raise ValueError("Укажите числовой VK_GROUP_ID в файле .env")

    return Settings(token=token, group_id=int(group_id_raw))
