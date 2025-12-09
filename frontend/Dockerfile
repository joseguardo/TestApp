# Frontend Dockerfile for pptxGeneration_alpha
# Build context: repository root
# Build command: docker build -f frontend/Dockerfile -t pptx-frontend .

# Stage 1: Build the React application
FROM node:18-alpine AS builder

WORKDIR /build

# Copy package files
COPY frontend/package*.json ./

# Install dependencies
RUN npm ci

# Copy source code
COPY frontend/ ./

# Build the application
# Set API URL via build arg (can be overridden)
ARG VITE_API_URL=http://localhost:8000
ENV VITE_API_URL=$VITE_API_URL

RUN npm run build

# Stage 2: Serve with nginx
FROM nginx:1.25-alpine

# Copy custom nginx configuration as template
COPY frontend/nginx.conf /etc/nginx/conf.d/default.conf.template

# Copy startup script
COPY frontend/start.sh /start.sh
RUN chmod +x /start.sh

# Copy built files from builder stage
COPY --from=builder /build/dist /usr/share/nginx/html

# Railway will set PORT dynamically
ENV PORT=80

# Start nginx with PORT substitution
CMD ["/start.sh"]
