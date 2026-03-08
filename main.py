from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from cltk import NLP
from cltk.core.data_types import Pipeline
from cltk.languages.pipelines import (
    LatinNormalizeProcess,
    LatinStanzaProcess,
)

from dictionary import LatinDictionary
from cache import FIFOCache

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)



pipeline = Pipeline(
    language="lat",
    description="Latin minimal pipeline",
    processes=[
        LatinNormalizeProcess,
        LatinStanzaProcess,
    ],
)

nlp = NLP(language="lat", custom_pipeline=pipeline, suppress_banner=True)

dictionary = LatinDictionary("data/latin_dict_es.json")
cache = FIFOCache(max_bytes=64 * 1024 * 1024)


@app.get("/analyze")
def analyze(word: str):
    word = word.lower().strip()

    cached = cache.get(word)
    if cached:
        return cached

    doc = nlp.analyze(word)
    w = doc.words[0]

    lemma = w.lemma.lower()
    definitions = dictionary.lookup(lemma, original=word)

    result = {
        "word": word,
        "lemma": lemma,
        "pos": w.upos,
        "definition": definitions if definitions else "Definición no encontrada",
    }

    print(f"{word}: {result}")

    cache.set(word, result)
    return result
