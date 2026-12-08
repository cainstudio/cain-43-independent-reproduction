# Clean-room image for the CAIN-43 / KSR-81R reproduction.
# No pip packages. No network is needed at run time.
FROM python:3.12.7-slim-bookworm

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONHASHSEED=0

RUN useradd --create-home --uid 10001 researcher
WORKDIR /work
COPY --chown=researcher:researcher . /work

USER researcher
CMD ["python", "evaluator/verify_frozen.py"]
