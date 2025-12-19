from __future__ import annotations


class Dataset:
    def __init__(self, dataset_id: int, name: str, source: str | None, category: str | None, size: int | None):
        self.__id = dataset_id
        self.__name = name
        self.__source = source
        self.__category = category
        self.__size = size

    def id(self) -> int:
        return self.__id

    def name(self) -> str:
        return self.__name

    def source(self) -> str | None:
        return self.__source

    def category(self) -> str | None:
        return self.__category

    def size(self) -> int | None:
        return self.__size

    def size_mb(self) -> float | None:
        if self.__size is None:
            return None
        return float(self.__size) / (1024 * 1024)

    def __str__(self) -> str:
        return f"Dataset(id={self.__id}, name={self.__name}, size={self.__size})"
