# Define python base image
FROM python:3.9-slim-buster

# set working directory
WORKDIR /app

# copy dependencies file
COPY ./requirements.txt .

# install from requirements.txt
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Copy the application code into the container
COPY ./app /app/app

# run fastapi server
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]