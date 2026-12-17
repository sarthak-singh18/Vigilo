FROM node:20-alpine AS web
WORKDIR /web
COPY frontend .
RUN npm install && npm run build
FROM python:3.12-slim
WORKDIR /app
COPY backend .
RUN pip install --no-cache-dir -r requirements.txt && python model.py
COPY --from=web /web/dist static
CMD ["sh","-c","uvicorn app:app --host 0.0.0.0 --port ${PORT:-8000}"]
