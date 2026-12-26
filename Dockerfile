FROM python:3.12-slim

WORKDIR /app

COPY requirements-lock.txt .
# The CPU build of PyTorch avoids several GB of GPU libraries.
RUN pip install --no-cache-dir uv \
    && uv pip install --system --no-cache --no-deps --torch-backend cpu -r requirements-lock.txt

# Download the embedding model now, so the container does not need the internet later.
ENV HF_HOME=/opt/huggingface
RUN python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('all-MiniLM-L6-v2')"
ENV HF_HUB_OFFLINE=1

COPY .streamlit .streamlit
COPY src src
COPY app.py .

# The index volume takes its owner from this folder.
RUN useradd --create-home app && mkdir -p data/chroma && chown -R app data
USER app

# Reachable from outside the container; compose.yaml publishes the port to this computer only.
ENV STREAMLIT_SERVER_ADDRESS=0.0.0.0
# Without this, Streamlit asks an external service for the public IP address.
ENV STREAMLIT_BROWSER_SERVER_ADDRESS=localhost
EXPOSE 8501
CMD ["python", "-m", "streamlit", "run", "app.py"]
