FROM python:3.13-slim
WORKDIR /srv
COPY services/ingest/requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt
COPY services/ingest ./services/ingest
CMD ["python", "/srv/services/ingest/consumer.py"]
