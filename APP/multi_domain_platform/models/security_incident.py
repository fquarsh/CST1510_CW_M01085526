from __future__ import annotations


class SecurityIncident:
    def __init__(self, incident_id: int, title: str, severity: str, status: str, date: str | None):
        self.__id = incident_id
        self.__title = title
        self.__severity = severity
        self.__status = status
        self.__date = date

    def id(self) -> int:
        return self.__id

    def title(self) -> str:
        return self.__title

    def severity(self) -> str:
        return self.__severity

    def status(self) -> str:
        return self.__status

    def date(self) -> str | None:
        return self.__date

    def update_status(self, new_status: str) -> None:
        self.__status = new_status

    def severity_level(self) -> int:
        mapping = {"low": 1, "medium": 2, "high": 3, "critical": 4}
        return mapping.get(str(self.__severity).strip().lower(), 0)

    def __str__(self) -> str:
        return f"SecurityIncident(id={self.__id}, title={self.__title}, severity={self.__severity}, status={self.__status})"
