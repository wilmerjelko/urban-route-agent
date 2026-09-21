# Imagen para ejecutar la aplicación web de Urban Route Agent
FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
EXPOSE 5000
CMD ["python", "-m", "flask", "--app", "web/app_web.py", "run", "--host", "0.0.0.0", "--port", "5000"]
