FROM cicirello/pyaction:3.14
ENV PYTHONUNBUFFERED=1

# installs uv
WORKDIR /workdir
COPY --from=ghcr.io/astral-sh/uv:0.11.3 /uv /uvx /bin/

COPY pyproject.toml uv.lock /workdir/
ARG INSTALL_LINT=false
ARG INSTALL_TESTS=false

# allows to install system-wide packages, evading .venv
ENV UV_PROJECT_ENVIRONMENT=/usr/local

RUN uv sync
RUN if [ "$INSTALL_LINT" = "true" ]; then uv sync --group lint; fi
# RUN if [ "$INSTALL_LINT" = "true" ]; then apt update && apt install git -y; fi
RUN if [ "$INSTALL_TESTS" = "true" ]; then uv sync --group test; fi

COPY . /workdir/


EXPOSE 8000
