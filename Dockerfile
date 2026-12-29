# The explorer as a host starts it: Python 3.12 and only explorer/requirements.txt.
#   docker build -t explorer .                         then  docker run --rm -p 8501:8501 explorer
#   docker build --target test -t explorer-tests .     then  docker run --rm explorer-tests
FROM python:3.12-slim AS base
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PYTHONUTF8=1 PIP_ROOT_USER_ACTION=ignore
RUN useradd --create-home --uid 10001 reader
WORKDIR /app
COPY explorer/requirements.txt explorer/requirements.txt
RUN pip install --no-cache-dir -q -r explorer/requirements.txt

FROM base AS test
RUN pip install --no-cache-dir -q "pytest>=8"
COPY . .
USER reader
CMD ["python", "-m", "pytest", "-q", "-p", "no:cacheprovider"]

FROM base AS live
COPY . .
USER reader
EXPOSE 8501
CMD ["streamlit", "run", "explorer/streamlit_app.py", "--server.port", "8501", "--server.headless", "true", "--browser.gatherUsageStats", "false"]
