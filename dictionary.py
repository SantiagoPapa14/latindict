import json
import os


class LatinDictionary:
    def __init__(self, path="data/latin_dict.json"):
        self.entries: dict[str, list[str]] = {}
        self.load(path)

    def load(self, path: str):
        if not os.path.exists(path):
            raise FileNotFoundError(f"Dictionary file not found: {path}")
        with open(path, encoding="utf-8") as f:
            self.entries = json.load(f)

    def lookup(self, lemma: str, original: str | None = None) -> str | None:
        for word in [lemma, original]:
            if not word:
                continue
            defs = self.entries.get(word.lower())
            if defs:
                if not isinstance(defs, str) and isinstance(defs, list):
                    return "; ".join(defs)
                return defs
        return None
