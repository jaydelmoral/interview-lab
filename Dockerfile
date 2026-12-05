# Interview Lab - runs the server AND compiles/executes the code you type inside the container.
# Build:  docker build -t interview-lab .
# Run:    see docker-compose.yml (recommended) or the README.
FROM eclipse-temurin:21-jdk-jammy

# Links the image to the repository (GitHub Container Registry shows it next to the code and gives the package the repository's permissions).
LABEL org.opencontainers.image.source="https://github.com/jaydelmoral/interview-lab" org.opencontainers.image.title="Interview Lab"

RUN apt-get update \
 && apt-get install -y --no-install-recommends python3 \
 && rm -rf /var/lib/apt/lists/* \
 && useradd --create-home --uid 10001 --shell /usr/sbin/nologin ilab

WORKDIR /app
COPY --chown=root:root server.py ./
COPY --chown=root:root interview_lab ./interview_lab
COPY --chown=root:root grader ./grader
COPY --chown=root:root web ./web
COPY --chown=root:root problems ./problems
COPY --chown=root:root tools ./tools
COPY --chown=root:root bank ./bank

# The optional editor (Monaco, MIT; pinned and hash-verified by tools/fetch_monaco.py). The published image is built with it
# (--build-arg INSTALL_EDITOR=1), so the suggestions, the underlines and the imports of the code assist are there. Off by default:
# a local build then needs no network for it, and the app keeps its plain text box.
ARG INSTALL_EDITOR=0
RUN if [ "$INSTALL_EDITOR" = "1" ]; then python3 tools/fetch_monaco.py --yes; fi

# Optional AI question generator (off unless ILAB_AI_PROVIDER=anthropic and the user provides ANTHROPIC_API_KEY):
#   docker build --build-arg INSTALL_AI=1 -t interview-lab .
ARG INSTALL_AI=0
RUN if [ "$INSTALL_AI" = "1" ]; then apt-get update && apt-get install -y --no-install-recommends python3-pip \
    && pip3 install --no-cache-dir anthropic && rm -rf /var/lib/apt/lists/*; fi

# Your data (your own problems + your results) lives in a volume mounted at /data
ENV ILAB_HOME=/data ILAB_HOST=0.0.0.0 ILAB_PORT=8765 PYTHONDONTWRITEBYTECODE=1
RUN mkdir /data && chown ilab:ilab /data
VOLUME /data

USER ilab
EXPOSE 8765
HEALTHCHECK --interval=30s --timeout=3s CMD python3 -c "import urllib.request as u; u.urlopen('http://127.0.0.1:8765/api/problems', timeout=2)" || exit 1
CMD ["python3", "server.py"]
