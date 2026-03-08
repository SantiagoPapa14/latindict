# ---------- BUILD STAGE ----------
FROM python:3.11-slim AS builder

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends git \
    && rm -rf /var/lib/apt/lists/*

RUN pip install --no-cache-dir --upgrade pip

COPY requirements.txt .

RUN echo "torch==2.6.0+cpu" > /constraints.txt

RUN pip install \
    --prefix=/install \
    --no-cache-dir \
    --constraint /constraints.txt \
    --extra-index-url https://download.pytorch.org/whl/cpu \
    -r requirements.txt

ENV PYTHONPATH="/install/lib/python3.11/site-packages"

RUN python -c "from cltk.data.fetch import FetchCorpus; FetchCorpus(language='lat').import_corpus('lat_models_cltk')"
RUN python -c "import stanza; stanza.download('la', model_dir='/root/stanza_resources')"


# ---------- RUNTIME STAGE ----------
FROM python:3.11-slim

WORKDIR /app

COPY --from=builder /install /usr/local
COPY --from=builder /root/cltk_data /root/cltk_data
COPY --from=builder /root/stanza_resources /root/stanza_resources

ENV STANZA_RESOURCES_DIR=/root/stanza_resources
ENV GIT_PYTHON_REFRESH=quiet

COPY main.py cache.py dictionary.py ./
COPY data/ data/

EXPOSE 8000
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
