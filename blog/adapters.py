from allauth.socialaccount.adapter import DefaultSocialAccountAdapter
from allauth.account.adapter import DefaultAccountAdapter
from allauth.socialaccount.models import SocialApp
from django.contrib.auth.models import User
from django.contrib.sites.models import Site
from django.core.exceptions import MultipleObjectsReturned
import re


class CustomSocialAccountAdapter(DefaultSocialAccountAdapter):
    """Custom adapter to use email as username for social accounts"""
    
    def get_app(self, request, provider, client_id=None):
        """
        Override to handle MultipleObjectsReturned gracefully
        """
        try:
            return super().get_app(request, provider, client_id=client_id)
        except MultipleObjectsReturned:
            # If multiple apps exist, get the first one for the current site
            site = Site.objects.get_current(request)
            apps = SocialApp.objects.filter(provider=provider, sites=site)
            if apps.exists():
                return apps.first()
            # Fallback to any app if no site-specific app found
            apps = SocialApp.objects.filter(provider=provider)
            if apps.exists():
                return apps.first()
            raise
    
    def populate_user(self, request, sociallogin, data):
        """
        Populate user fields from social account data.
        Use email as username if available.
        """
        user = super().populate_user(request, sociallogin, data)
        
        # Get email from social account - try multiple sources
        email = (
            data.get('email') or 
            sociallogin.account.extra_data.get('email') or
            sociallogin.email
        )
        
        if email:
            # Use the part before @ as username (most people know their email)
            username = email.split('@')[0]
            
            # Remove any invalid characters for username
            username = re.sub(r'[^a-zA-Z0-9._-]', '', username)
            
            # Ensure username is not empty and is valid length
            if not username or len(username) < 3:
                # If username is too short, use a combination
                username = email.split('@')[0] + email.split('@')[1].split('.')[0]
                username = re.sub(r'[^a-zA-Z0-9._-]', '', username)
            
            # Truncate if too long (Django username max is 150)
            if len(username) > 150:
                username = username[:147]
            
            # Ensure username is unique
            base_username = username
            counter = 1
            while User.objects.filter(username=username).exists():
                suffix = str(counter)
                if len(base_username) + len(suffix) > 150:
                    base_username = base_username[:150 - len(suffix)]
                username = f"{base_username}{suffix}"
                counter += 1
            
            user.username = username
            user.email = email
        
        return user

