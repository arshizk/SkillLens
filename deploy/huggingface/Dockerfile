# Hugging Face Space: builds the SkillLens dashboard from the public GitHub repository.
# Upload this file, README.md and skilllens.sqlite to the Space (Files tab).
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1 \
    STREAMLIT_BROWSER_GATHER_USAGE_STATS=false

RUN apt-get update && apt-get install -y --no-install-recommends git && rm -rf /var/lib/apt/lists/* \
 && useradd -m -u 1000 app
# a fixed version of the code, so the demo does not change by accident
ARG REPO=https://github.com/arshizk/SkillLens.git
ARG REF=v0.3
RUN git clone --depth 1 --branch ${REF} ${REPO} /app
WORKDIR /app
RUN pip install -r requirements.txt && python scripts/download_skillspan.py
COPY skilllens.sqlite data/skilllens.sqlite
RUN chown -R app:app /app

USER app
EXPOSE 7860
CMD ["streamlit", "run", "dashboard/app.py", "--server.address=0.0.0.0", "--server.port=7860", "--server.headless=true", "--client.toolbarMode=minimal"]
