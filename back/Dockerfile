FROM python:3.13-slim
WORKDIR /iris/back
ENV PYTHONPATH=/iris/back/src PYTHONDONTWRITEBYTECODE=1 IRIS_DATA=/data IRIS_KEYS=/keys
RUN apt-get update && apt-get install -y --no-install-recommends libgl1 libglib2.0-0 libportaudio2 libgomp1 && rm -rf /var/lib/apt/lists/* && useradd --create-home iris && mkdir /data /keys && chown iris /data /keys /iris/back
COPY requirements.txt gpu.txt ./
ARG REQUIREMENTS=requirements.txt
RUN pip install --no-cache-dir -r "$REQUIREMENTS"
COPY src ./src
COPY --chown=iris assets.py .
USER iris
RUN python assets.py
CMD ["python","-m","uvicorn","app.bootstrap.factory:create","--factory","--host","0.0.0.0","--port","8000","--ws-max-queue","1","--ws-max-size","8388608","--no-access-log"]
