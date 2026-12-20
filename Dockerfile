# SkillLens dashboard in a container.
#   docker build -t skilllens .
#   docker run -p 8501:8501 skilllens        then open http://localhost:8501
# Needs data/skilllens.sqlite (python scripts/build_db.py) in the folder you build from.
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1 \
    STREAMLIT_BROWSER_GATHER_USAGE_STATS=false

RUN useradd -m -u 1000 app
WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY src/ src/
COPY dashboard/ dashboard/
COPY scripts/download_skillspan.py scripts/
COPY data/skilllens.sqlite data/
# training split for the live extractor tab (public, MIT licence)
RUN python scripts/download_skillspan.py && chown -R app:app /app

USER app
ARG PORT=8501
ENV PORT=${PORT}
EXPOSE ${PORT}
HEALTHCHECK CMD python -c "import urllib.request,os; urllib.request.urlopen(f'http://localhost:{os.environ[\"PORT\"]}/_stcore/health')"
CMD streamlit run dashboard/app.py --server.address=0.0.0.0 --server.port=${PORT} --server.headless=true --client.toolbarMode=minimal
