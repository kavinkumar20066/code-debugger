# =============================================================================
# frontend/Dockerfile
# =============================================================================
# Dockerfile for the React + Vite frontend in development mode.
#
# In development we run `npm run dev` (Vite dev server with HMR).
# The source is mounted as a volume from the host, so edits are reflected
# immediately without rebuilding the Docker image.
# =============================================================================

FROM node:20-alpine

WORKDIR /app

# Copy package files first to leverage Docker layer caching.
# npm install is only re-run when package.json or lock file changes.
COPY package*.json ./

# Install dependencies
RUN npm install

# Copy the rest of the source code
COPY . .

# Expose Vite's default dev server port
EXPOSE 5173

# Start Vite dev server
# --host 0.0.0.0 makes it accessible from outside the container (required for Docker)
CMD ["npm", "run", "dev", "--", "--host", "0.0.0.0"]
