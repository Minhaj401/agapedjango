import multiprocessing

# Number of worker processes for handling requests
workers = multiprocessing.cpu_count() * 2 + 1
# Maximum number of requests a worker will process before restarting
max_requests = 1000
max_requests_jitter = 50
# How long workers have to handle a request (600 seconds = 10 minutes)
# Increased to handle long TTS generation for large texts
timeout = 600
# Keep-alive connection timeout
keepalive = 24
worker_class = 'sync'
threads = 4

# Logging
accesslog = '-'
errorlog = '-'
loglevel = 'info'

# Prevent worker timeout - increased to match main timeout
graceful_timeout = 600