FROM public.ecr.aws/lambda/python:3.10

# Install basic system dependencies
RUN yum install -y \
    unzip \
    && yum clean all

# Install Python dependencies
COPY requirements.txt ${LAMBDA_TASK_ROOT}
RUN pip install -r requirements.txt

# Copy Lambda function code
COPY lambda_function.py ${LAMBDA_TASK_ROOT}
COPY main.py ${LAMBDA_TASK_ROOT}

CMD [ "lambda_function.lambda_handler" ]
