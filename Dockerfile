FROM ghcr.io/astral-sh/uv:python3.13-alpine

WORKDIR /app

COPY ./ /app

#RUN cd /app && uv sync

RUN --mount=type=cache,id=custom-pip,target=/root/.cache/pip pip3 install -r /app/req.txt

CMD ["python3", "manage.py", "runserver", "0:8000"]