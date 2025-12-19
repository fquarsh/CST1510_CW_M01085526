from __future__ import annotations


class User:
    def __init__(self, username: str, password_hash: str, role: str):
        self.__username = username
        self.__password_hash = password_hash
        self.__role = role

    def username(self) -> str:
        return self.__username

    def role(self) -> str:
        return self.__role

    def password_hash(self) -> str:
        return self.__password_hash

    def __str__(self) -> str:
        return f"User(username={self.__username}, role={self.__role})"
