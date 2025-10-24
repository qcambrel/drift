FROM osgeo/gdal:ubuntu-small-3.6.3

RUN apt-get update && apt-get install -y python3-pip

WORKDIR /app
COPY requirements.txt .

RUN python -m pip install --upgrade pip \
 && pip install --no-cache-dir "numpy>=2.0"

RUN pip install --no-cache-dir -r requirements.txt

COPY app.py .
COPY observations.yml .
COPY features /app/features
COPY metrics /app/metrics
COPY plotting /app/plotting

CMD ["streamlit", "run", "app.py"]