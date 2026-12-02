FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt \
    && useradd --create-home --uid 10001 app \
    && install -d -o app -g app /app/data /app/staticroot
COPY --chown=app:app . .
USER app
ENV FPHL_DB_PATH=/app/data/db.sqlite3 MEDIA_ROOT=/app/data/media PRIVATE_MEDIA_ROOT=/app/data/private-media
RUN DJANGO_DEBUG=1 python manage.py collectstatic --noinput
EXPOSE 8000
CMD ["sh", "-c", "python manage.py migrate --noinput && exec gunicorn -c deploy/prod.py"]
