from django.utils.deprecation import MiddlewareMixin
import time
import logging

logger = logging.getLogger(__name__)

class TimeoutMiddleware(MiddlewareMixin):
    def process_request(self, request):
        request.start_time = time.time()

    def process_response(self, request, response):
        if hasattr(request, 'start_time'):
            total_time = time.time() - request.start_time
            if total_time > 10:  # Log requests that take more than 10 seconds
                logger.warning(
                    f"Slow request: {request.method} {request.path} "
                    f"took {total_time:.2f} seconds"
                )
        return response