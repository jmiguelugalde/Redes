FROM ubuntu:22.04

ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        apache2-utils \
        ca-certificates \
        mysql-client-core-8.0 \
    && command -v ab \
    && command -v mysqlslap \
    && rm -rf /var/lib/apt/lists/*

ENTRYPOINT ["/bin/bash", "-lc"]
CMD ["ab -V && mysqlslap --version"]
