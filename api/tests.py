from rest_framework.test import APITestCase
from rest_framework import status
from django.contrib.auth import get_user_model
from .models import Movie, Comments

User = get_user_model()

class CommentUpdateDeleteAPITests(APITestCase):

    def setUp(self):
        # Create users
        self.owner = User.objects.create_user(
            username="owneruser", 
            email="owner@example.com", 
            password="password123"
        )
        self.non_owner = User.objects.create_user(
            username="otheruser", 
            email="other@example.com", 
            password="password123"
        )
        self.admin = User.objects.create_superuser(
            username="adminuser", 
            email="admin@example.com", 
            password="adminpassword123"
        )

        # Create a test movie
        self.movie = Movie.objects.create(
            title="Inception",
            description="A thief who steals corporate secrets...",
            genre="Sci-Fi"
        )

        # Create a test comment owned by owner
        self.comment = Comments.objects.create(
            movie=self.movie,
            user=self.owner,
            text="Loved the movie!"
        )

        self.detail_url = f"/api/comment/{self.comment.id}/"

    # PUT Tests
    def test_put_comment_by_owner(self):
        """Test that the owner of a comment can update their comment review"""
        self.client.force_authenticate(user=self.owner)
        data = {
            "movie": self.movie.id,
            "text": "Actually, it was just okay."
        }
        response = self.client.put(self.detail_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        # Verify changes in DB
        self.comment.refresh_from_db()
        self.assertEqual(self.comment.text, "Actually, it was just okay.")

    def test_put_comment_by_non_owner(self):
        """Test that a non-owner cannot update someone else's comment"""
        self.client.force_authenticate(user=self.non_owner)
        data = {
            "movie": self.movie.id,
            "text": "Trying to modify this comment."
        }
        response = self.client.put(self.detail_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        
        # Verify no changes in DB
        self.comment.refresh_from_db()
        self.assertEqual(self.comment.text, "Loved the movie!")

    def test_put_comment_by_admin_denied(self):
        """Test that admins are prohibited from updating other users' reviews"""
        self.client.force_authenticate(user=self.admin)
        data = {
            "movie": self.movie.id,
            "text": "Admin trying to edit this."
        }
        response = self.client.put(self.detail_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    # DELETE Tests
    def test_delete_comment_by_owner(self):
        """Test that the owner can delete their own comment review"""
        self.client.force_authenticate(user=self.owner)
        response = self.client.delete(self.detail_url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Comments.objects.filter(pk=self.comment.id).exists())

    def test_delete_comment_by_non_owner_denied(self):
        """Test that a non-owner is blocked from deleting someone else's comment"""
        self.client.force_authenticate(user=self.non_owner)
        response = self.client.delete(self.detail_url)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertTrue(Comments.objects.filter(pk=self.comment.id).exists())

    def test_delete_comment_by_admin(self):
        """Test that an admin is allowed to delete users' comments"""
        self.client.force_authenticate(user=self.admin)
        response = self.client.delete(self.detail_url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Comments.objects.filter(pk=self.comment.id).exists())
