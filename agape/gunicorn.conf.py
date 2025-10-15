import multiprocessing

# Number of worker processes for handling requests
workers = multiprocessing.cpu_count() * 2 + 1
# Maximum number of requests a worker will process before restarting
max_requests = 1000
max_requests_jitter = 50
# How long workers have to handle a request (300 seconds = 5 minutes)
timeout = 300
# Keep-alive connection timeout
keepalive = 24
worker_class = 'sync'
threads = 4

# Logging
accesslog = '-'
errorlog = '-'
loglevel = 'info'

# Prevent worker timeout
graceful_timeout = 300