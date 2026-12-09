FROM python:3.13-slim
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
RUN groupadd -g 10001 ritmo && useradd -u 10001 -g ritmo -M ritmo && mkdir /data /backups && chown ritmo:ritmo /data /backups
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY --chown=ritmo:ritmo . .
USER ritmo
ENV RITMO_DB=/data/ritmo.sqlite3
EXPOSE 8765
CMD ["python","servidor_ritmo.py"]
