import time
from django.core.cache import cache
from django.conf import settings
from django.http import HttpResponse  # Use standard HttpResponse instead

class RateLimitMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response
        # Default: 60 requests per minute
        self.rate_limit = getattr(settings, 'RATE_LIMIT_DEFAULT', 60)
        self.per_seconds = 60
        
    def __call__(self, request):
        # Get client IP
        ip = self.get_client_ip(request)
        
        # Generate cache keys for this IP
        counts_key = f"rl_count_{ip}"
        first_req_key = f"rl_first_{ip}"
        
        # Get current counts from cache
        count = cache.get(counts_key, 0)
        first_request = cache.get(first_req_key, time.time())
        
        # Calculate time window
        now = time.time()
        time_passed = now - first_request
        
        if time_passed > self.per_seconds:
            # Reset if time window expired
            count = 0
            first_request = now
        
        # Increment request count
        count += 1
        
        if count > self.rate_limit:
            return HttpResponse("Rate limit exceeded. Please try again later.", status=429)
        
        # Update cache
        timeout = int(self.per_seconds - time_passed)
        cache.set(counts_key, count, timeout=timeout)
        cache.set(first_req_key, first_request, timeout=timeout)
        
        return self.get_response(request)
    
    def get_client_ip(self, request):
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            return x_forwarded_for.split(',')[0]
        return request.META.get('REMOTE_ADDR')