FROM ubuntu:latest
LABEL authors="devisono"

ENTRYPOINT ["top", "-b"]