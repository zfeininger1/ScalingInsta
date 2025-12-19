# Stage 1: Builder
FROM public.ecr.aws/lambda/python:3.10 as builder

# Install build dependencies
RUN yum install -y \
    gcc \
    tar \
    gzip \
    && yum clean all

# Install Rust for tiktoken build
RUN curl https://sh.rustup.rs -sSf | sh -s -- -y
ENV PATH="/root/.cargo/bin:${PATH}"

# Copy requirements file
COPY requirements.txt .

# Install Python dependencies to a temporary location
# Using --no-cache-dir to keep the builder stage smaller too
RUN pip install --upgrade pip && \
    pip install --no-cache-dir \
    torch==2.0.1+cpu torchvision==0.15.2+cpu \
    --extra-index-url https://download.pytorch.org/whl/cpu \
    --target /tmp/dependencies \
    -r requirements.txt

# Stage 2: Final Runtime
FROM public.ecr.aws/lambda/python:3.10

# Install runtime system dependencies
# ffmpeg: for video processing
# imagemagick: for moviepy text generation
# ghostscript: required by imagemagick
# liberation-sans-fonts: High-quality TrueType fonts for text overlays
# dejavu-sans-fonts: Fallback TrueType fonts
RUN yum install -y \
    ffmpeg \
    ImageMagick \
    ghostscript \
    urw-fonts \
    liberation-sans-fonts \
    dejavu-sans-fonts \
    && yum clean all

# Copy installed dependencies from builder
COPY --from=builder /tmp/dependencies ${LAMBDA_TASK_ROOT}

# Copy source code
COPY src ${LAMBDA_TASK_ROOT}/src

# Copy lambda handler
COPY lambda_function.py ${LAMBDA_TASK_ROOT}

# Set the CMD to your handler
CMD [ "lambda_function.lambda_handler" ]
