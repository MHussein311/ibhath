
FROM python:3.9-slim-buster


RUN apt-get update && apt-get install -y --no-install-recommends \
    tesseract-ocr \
    tesseract-ocr-ara \
    poppler-utils \
    && apt-get clean && rm -rf /var/lib/apt/lists/*

WORKDIR /app


COPY ./requirements.txt .
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt


COPY ./process_ocr.py .


COPY ./tessdata /usr/share/tesseract-ocr/4.00/tessdata

CMD ["python", "process_ocr.py"]