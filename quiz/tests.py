from django.test import TestCase, Client
from django.urls import reverse
from time import sleep

class RateLimitMiddlewareTest(TestCase):
    def setUp(self):
        self.client = Client()
        
    def test_rate_limiting(self):
        """Test that rate limiting is working correctly"""
        url = reverse('get_questions')  # Replace with your actual URL name
        
        # Make 60 requests (should be allowed)
        for _ in range(60):
            response = self.client.get(url)
            self.assertEqual(response.status_code, 200)
        
        # The 61st request should be rate limited
        response = self.client.get(url)
        self.assertEqual(response.status_code, 429)
        self.assertEqual(response.content.decode(), "Rate limit exceeded. Please try again later.")
        
        # Test that admin URLs are not rate limited
        admin_url = '/admin/login/'
        for _ in range(70):  # Try more than the limit
            response = self.client.get(admin_url)
            self.assertEqual(response.status_code, 200)
            
    def test_rate_limit_reset(self):
        """Test that rate limit resets after the time window"""
        url = reverse('get_questions')  # Replace with your actual URL name
        
        # Make 60 requests
        for _ in range(60):
            response = self.client.get(url)
            self.assertEqual(response.status_code, 200)
        
        # The 61st request should be rate limited
        response = self.client.get(url)
        self.assertEqual(response.status_code, 429)
        
        # Wait for 60 seconds for the rate limit to reset
        sleep(60)
        
        # Should be able to make requests again
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)