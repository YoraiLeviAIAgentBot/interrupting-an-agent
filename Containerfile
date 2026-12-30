# Everything the experiment needs, with the versions we used. Nothing of a login is in here.
FROM docker.io/library/python:3.14-slim-trixie
ARG CLAUDE_CODE=2.1.358
ARG CONSOLE2SVG=0.10.2
RUN apt-get update \
 && apt-get install -y --no-install-recommends bash ca-certificates curl procps tmux \
 && case "$(dpkg --print-architecture)" in amd64) a=x64 ;; arm64) a=arm64 ;; esac \
 && curl -fsSL -o /tmp/c2s.deb "https://github.com/arika0093/console2svg/releases/download/v$CONSOLE2SVG/console2svg.$a.deb" \
 && apt-get install -y --no-install-recommends /tmp/c2s.deb && rm /tmp/c2s.deb && rm -r /var/lib/apt/lists \
 && useradd -m tester && mkdir /work && chown tester /work
USER tester
ENV LANG=C.UTF-8 TERM=xterm-256color PATH=/home/tester/.local/bin:/usr/local/bin:/usr/bin:/bin DISABLE_AUTOUPDATER=1
RUN curl -fsSL https://claude.ai/install.sh | bash -s -- "$CLAUDE_CODE" \
 && echo '{"hasCompletedOnboarding": true, "theme": "dark"}' > /home/tester/.claude.json
COPY --chown=tester kit /work/kit
COPY --chown=tester gallery/captions.json /work/gallery/captions.json
WORKDIR /work/kit
ENTRYPOINT ["python3", "-B"]
CMD ["matrix.py", "--only", "opus,medium,key,how far", "--casts", "/work/recordings/main", "--out", "/work/results/main.jsonl"]
