FROM python:3.11-slim

WORKDIR /opt/opencti-connector-offensive-agency

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY src/ .

ENTRYPOINT ["python", "main.py"]
