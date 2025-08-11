# Dockerfile for building Lambda Layer with dependencies
FROM public.ecr.aws/lambda/python:3.9

# Install system dependencies
RUN yum update -y && \
    yum install -y zip && \
    yum clean all

# Set working directory
WORKDIR /var/task

# Copy requirements file
COPY backend/requirements.txt .

# Create layer directory structure
RUN mkdir -p /opt/python

# Install Python dependencies to layer directory
RUN pip install -r requirements.txt -t /opt/python/

# Create the layer zip file
RUN cd /opt && zip -r /var/task/lambda_layer.zip python/

# Copy backend code
COPY backend/ ./backend/

# Create Lambda deployment package
RUN cd backend && zip -r ../lambda_package.zip .

# Default command
CMD ["echo", "Lambda packages created successfully"]