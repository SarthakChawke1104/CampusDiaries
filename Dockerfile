FROM python:3.14-slim

WORKDIR /app

COPY requirements.txt .
RUN python -m pip install --no-cache-dir -r requirements.txt

COPY main.py database.py models.py ./

CMD ["fastapi", "run", "main.py", "--host", "0.0.0.0", "--port", "8000"]