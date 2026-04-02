FROM public.ecr.aws/lambda/python:3.10

# copiar arquivos
COPY app.py .
COPY inference.py .
COPY model.pkl .
COPY requirements.txt .

# instalar dependências
RUN pip install -r requirements.txt

# comando do Lambda
CMD ["app.handler"]