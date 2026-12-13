# PP-07 starter: how CardHub's image was built "as built". It works, and that is the problem.
FROM python:latest
RUN apt-get update && apt-get install -y curl vim netcat-openbsd
WORKDIR /app
COPY . .
RUN pip install -r requirements.txt
ENV PROCESSOR_API_KEY=changeme
EXPOSE 80
CMD uvicorn app.main:app --host 0.0.0.0 --port 80
