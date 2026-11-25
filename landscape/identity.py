"""Map any spelling of a model or scaffold to its canonical id (P1.3).

No fuzzy matching: a name that matches nothing must be reviewed, never guessed.
"""

import re


class UnknownName(LookupError):
    pass


def normalise(name: str) -> str:
    """Casefold; runs of spaces, '.', '_' and any dash (incl. U+2011) become one '-'."""
    return re.sub(r"[\s._\-\u2010-\u2015]+", "-", name.casefold()).strip("-")


def _keys(entity) -> set[str]:
    return {normalise(k) for k in (entity.id, entity.name, *entity.aliases)}


def index_errors(kind: str, entities: list) -> list[str]:
    """Readable errors for spellings that would match two different entities."""
    owner: dict[str, str] = {}
    errors = []
    for e in entities:
        for key in sorted(_keys(e)):
            other = owner.setdefault(key, e.id)
            if other != e.id:
                errors.append(
                    f"{kind}.yaml: entry {e.id}: aliases: '{key}' also matches {other}"
                )
    return errors


class Resolver:
    def __init__(self, kind: str, entities: list):
        self.kind = kind  # "model" or "scaffold"
        self._ids: dict[str, str] = {}
        for e in entities:
            for key in _keys(e):
                self._ids.setdefault(key, e.id)

    def resolve(self, name: str) -> str:
        try:
            return self._ids[normalise(name)]
        except KeyError:
            raise UnknownName(
                f"unknown {self.kind} '{name}': add it, "
                f"or an alias, to data/{self.kind}s.yaml"
            ) from None
