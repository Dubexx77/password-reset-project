from django.test import TestCase
from django.contrib.auth.models import User
from django.urls import reverse
from django.utils import timezone
from datetime import timedelta
from authentication.models import ResetToken

class CustomPasswordResetTests(TestCase):

    def setUp(self):
        # Set up a test user in our dummy database
        self.user_email = "student@school.edu"
        self.user = User.objects.create_user(
            username="testuser", 
            email=self.user_email, 
            password="OldPassword123!"
        )

    def test_password_policy_enforcement(self):
        """1. VALIDATION TEST: Checks that weak passwords are rejected"""
        token_obj = ResetToken.objects.create(user=self.user)
        url = reverse('password_reset_confirm', kwargs={'token': token_obj.token})
        
        # Try a weak, entirely numeric password
        response = self.client.post(url, {'password1': '12345', 'password2': '12345'})
        
        # The page should reload (status 200) and show an error, NOT redirect
        self.assertEqual(response.status_code, 200)
        self.assertIn("Password must be at least 8 characters long.", response.context['errors'])

    def test_one_time_token_use(self):
        """2. VALIDATION TEST: Checks that a token cannot be reused"""
        token_obj = ResetToken.objects.create(user=self.user)
        url = reverse('password_reset_confirm', kwargs={'token': token_obj.token})
        
        # Use the token successfully the first time
        response = self.client.post(url, {'password1': 'ValidNewPassword123!', 'password2': 'ValidNewPassword123!'})
        self.assertEqual(response.status_code, 302) # Redirects to success page
        
        # Try to use the EXACT SAME token again
        response2 = self.client.get(url)
        # It should now say the link is invalid
        self.assertFalse(response2.context['validlink'])

    def test_token_expiry(self):
        """3. VALIDATION TEST: Checks that a token automatically expires after 24 hours"""
        token_obj = ResetToken.objects.create(user=self.user)
        
        # Artificially age the token in the database to 25 hours ago
        token_obj.created_at = timezone.now() - timedelta(hours=25)
        token_obj.save()
        
        url = reverse('password_reset_confirm', kwargs={'token': token_obj.token})
        response = self.client.get(url)
        
        # The system should flag it as invalid link
        self.assertFalse(response.context['validlink'])