from msgspec import Struct


class SuggestionRaw(Struct, frozen=True, kw_only=True):
    query: str
    ids: dict[str, int]
    suggestions: list[str]
    redirects: list[str]
    images: dict[str, str | None]

    @property
    def prettify(self) -> list["Suggestion"]:
        return [
            Suggestion(
                page_id=(id := self.ids[name]),
                title=name,
                image=self.images[str(id)]
            )
            for name in self.suggestions
        ]


class Suggestion(Struct, frozen=True):
    page_id: int
    title: str
    image: str | None = None
