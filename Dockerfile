# Use an official lightweight Python runtime engine base image
FROM python:3.11-slim

# Set the working execution directory inside the container
WORKDIR /app

# Copy the requirements file into the container
COPY requirements.txt .

# Install the Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of your backend application code
COPY . .

# Expose the internal port FastAPI runs on
EXPOSE 10000

# Execute the Uvicorn web server on launch
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "10000"]
