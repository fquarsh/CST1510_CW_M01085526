from __future__ import annotations


class ITTicket:
    def __init__(self, ticket_id: int, title: str, priority: str, status: str, created_date: str | None):
        self.__id = ticket_id
        self.__title = title
        self.__priority = priority
        self.__status = status
        self.__created_date = created_date
        self.__assigned_to = None

    def id(self) -> int:
        return self.__id

    def title(self) -> str:
        return self.__title

    def priority(self) -> str:
        return self.__priority

    def status(self) -> str:
        return self.__status

    def created_date(self) -> str | None:
        return self.__created_date

    def assign_to(self, staff: str) -> None:
        self.__assigned_to = staff

    def close_ticket(self) -> None:
        self.__status = "resolved"

    def __str__(self) -> str:
        return f"ITTicket(id={self.__id}, title={self.__title}, priority={self.__priority}, status={self.__status})"
