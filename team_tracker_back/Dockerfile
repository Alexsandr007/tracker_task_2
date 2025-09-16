FROM python:3.8.10
LABEL maintainer="ffoctopus@gmail.com"

ENV PYTHONUNBUFFERED 1
ENV PYTHONDONTWRITEBYTECODE=1
WORKDIR /app/

# COPY ./apps /app/apps
# COPY ./task_tracker_project /app/task_tracker_project
# COPY ./templates /app/templates
# COPY ./manage.py /app/manage.py
COPY ./requirements.txt ./requirements.txt

EXPOSE 8000

RUN python -m venv /.venv && \
    /.venv/bin/pip install --upgrade pip && \
    /.venv/bin/pip install -r requirements.txt

ENV PATH="/.venv/bin:$PATH"

ADD https://github.com/ufoscout/docker-compose-wait/releases/download/2.9.0/wait /wait
RUN chmod +x /wait
