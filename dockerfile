FROM python:3.11-slim
WORKDIR /app
COPY app.py .
RUN pip install flask requests werkzeug
EXPOSE 5027
CMD ["python", "app.py"]
