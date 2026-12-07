FROM python:3.11-slim
WORKDIR /app
ENV PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1 ASK_HOST=0.0.0.0 PORT=7860 ASK_THREADS=2 ASK_BASE_MODEL=/opt/ask-model ASK_ALLOWED_ORIGINS=https://yuxuandu7-spec.github.io
RUN pip install 'torch>=2.6,<3' --index-url https://download.pytorch.org/whl/cpu
RUN pip install 'numpy>=2,<3' transformers==4.57.6 peft==0.22.0 accelerate==1.16.0 sentencepiece==0.2.3
RUN python -c "from huggingface_hub import snapshot_download; snapshot_download('Qwen/Qwen3-4B', local_dir='/opt/ask-model', allow_patterns=['*.json','*.safetensors','*.txt','*.model','LICENSE'])"
COPY . /app
EXPOSE 7860
CMD ["python", "server.py"]
