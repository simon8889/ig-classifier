"""Modelos de entrada/salida. La validación estricta es el control principal contra datos malformados."""
import re
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

from . import config

Category = Literal["informativa", "opinion", "satira", "afirmacion_verificable", "ambigua"]
_CONTROL_CHARS = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")


class LoginIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    username: str = Field(min_length=3, max_length=32, pattern=r"^[A-Za-z0-9_.-]+$")
    password: str = Field(min_length=1, max_length=128)


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
    role: str
    expires_in: int


class PostIn(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    external_id: str = Field(pattern=r"^[A-Za-z0-9_-]{3,64}$")
    text: str = Field(min_length=3, max_length=config.MAX_TEXT_CHARS)
    author_handle: str | None = Field(default=None, pattern=r"^@?[A-Za-z0-9._]{1,30}$")

    @field_validator("text")
    @classmethod
    def strip_control_chars(cls, v: str) -> str:
        return _CONTROL_CHARS.sub("", v)


class BatchIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    posts: list[PostIn] = Field(min_length=1, max_length=100)


class ReviewIn(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    human_category: Category
    notes: str | None = Field(default=None, max_length=500)
