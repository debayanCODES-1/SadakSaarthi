FROM python:3.13-slim
WORKDIR /srv
COPY services/api/requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt
COPY services/api ./services/api
COPY packages/engine-py ./packages/engine-py
COPY packages/contracts ./packages/contracts
COPY vehicle-profiles ./vehicle-profiles
ENV PYTHONPATH=/srv/services/api:/srv/packages/engine-py
EXPOSE 8000
CMD ["sh", "-c", "alembic -c /srv/services/api/alembic.ini upgrade head && uvicorn main:app --app-dir /srv/services/api --host 0.0.0.0 --port 8000"]
