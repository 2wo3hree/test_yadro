FROM ubuntu:22.04

ENV DEBIAN_FRONTEND=noninteractive \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

RUN apt-get update \
 && apt-get install -y --no-install-recommends \
        python3 \
        python3-pip \
        ca-certificates \
 && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY section1/requirements.txt ./
RUN pip3 install --no-cache-dir -r requirements.txt

COPY section1/http_check.py ./

CMD ["python3", "-u", "http_check.py"]
