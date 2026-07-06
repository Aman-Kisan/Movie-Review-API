from datetime import timedelta
from django.utils import timezone
from rest_framework.authentication import TokenAuthentication
from rest_framework.exceptions import AuthenticationFailed

class ExpiringTokenAuthentication(TokenAuthentication):
    
    def authenticate_credentials(self,key):
         # Get the standard Token model
        model = self.get_model()
        try:
            token = model.objects.select_related('user').get(key=key)
        except model.DoesNotExist:
            raise AuthenticationFailed("Invalid token")
        
        if not token.user.is_active:
            raise AuthenticationFailed("User inactive or deleted.")
        
        # Check if the token is older than the expiration period
        token_age = timezone.now() - token.created
        expiration_limit = timedelta(minutes=20)

        if token_age > expiration_limit:
        # Delete the expired token from database so it cannot be used again
            token.delete()
            raise AuthenticationFailed("Token has expired.")

        # Token is valid
        return (token.user, token)