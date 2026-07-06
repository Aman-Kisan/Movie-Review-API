# pyrefly: ignore [missing-import]
from django.shortcuts import render

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.authtoken.models import Token
from rest_framework.permissions import AllowAny,IsAuthenticated

# pyrefly: ignore [missing-import]
from django.contrib.auth import authenticate
from django.shortcuts import get_object_or_404
from django.http import Http404

from .models import *
from .serializers import *



class RegisterView(APIView):
    permission_classes = [AllowAny]

    def post(self,request):
        serializer = RegisterSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            token, _ = Token.objects.get_or_create(user=user)
            return Response({
                "user":UserSerializer(user).data,
                "token":token.key
            },status = status.HTTP_201_CREATED)

        return Response(serializer.errors,status=status.HTTP_400_BAD_REQUEST)


class LoginView(APIView):
    permission_classes = [AllowAny]

    def post(self,request):
        username = request.data.get('username')
        password = request.data.get('password')

        if not username or not password:
            return Response(
            {"error":"Please provide both username and password"},
            status = status.HTTP_400_BAD_REQUEST
            )
        
        user = authenticate(username=username,password=password)

        if user is not None:
            token,_ = Token.objects.get_or_create(user=user)
            return Response(
                {"token":token.key,
                "username":user.username},
                status = status.HTTP_200_OK
            )
        
        return Response({"error":"Invalid Credentials"}, status=status.HTTP_400_BAD_REQUEST)


class LogoutView(APIView):

    permission_classes = [IsAuthenticated]

    def post(self,request):
         # request.user.auth_token refers to the Token model linked to the User
        request.user.auth_token.delete()
        return Response({"detail":"Logout Successfully"},status=status.HTTP_200_OK)

class MovieView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self,request):
        movies = Movie.objects.all()
        serializer = MovieSerializer(movies,many=True)
        return Response(serializer.data,status=status.HTTP_200_OK)
        
    def post(self,request):
        if not request.user.is_authenticated or not request.user.is_staff:
            return Response(
                {"detail":"You do not have permission to perform this action."},
                status=status.HTTP_403_FORBIDDEN
            )

        serializer = MovieSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data,status=status.HTTP_201_CREATED)
        return Response(serializer.error,status=status.HTTP_400_BAD_REQUEST)
        


class MovieDetailView(APIView):

    permission_classes = [IsAuthenticated]

    def get_object(self,pk):
        try:
            return Movie.objects.get(pk=pk)
        except Movie.DoesNotExist:
            return Response(status=status.HTTP_400_BAD_REQUEST)
    
    def get(self,request,pk):

        movie = self.get_object(pk)
        serializer = MovieSerializer(movie)
        return Response(serializer.data,status = status.HTTP_200_OK)

    
    def put(self,request,pk):

        if  not request.user.is_staff:
            return Response(
                {"detail":"You do not have permission to perform this action."},
                status = status.HTTP_403_FORBIDDEN
                )

        movie = self.get_object(pk)
        serializer = MovieSerializer(movie,data = request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data,status = status.HTTP_200_OK)

        return Response(serializer.errors,status=status.HTTP_400_BAD_REQUEST)

    def delete(self,request,pk):

        if not request.user.is_staff:
            return Response(
                {"detail":"You do not have permission to perform this action."},
                status = status.HTTP_403_FORBIDDEN
                )
        movie = self.get_object(pk)
        movie.delete()
        return Response({"details":"Delete Successfully"},status=status.HTTP_204_NO_CONTENT)


class UserView(APIView):

    permission_classes = [IsAuthenticated]
        
    def get(self,request):
        user = CustomUser.objects.filter(is_staff=False)
        serializer = UserSerializer(user,many=True)
        return Response(serializer.data,status = status.HTTP_200_OK)
        


class CommentListView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self,request):

        def fetchForUser(request):
            comments = Comments.objects.filter(user=request.user)
            serializer = CommentSerializer(comments,many=True)
            return Response(serializer.data,status = status.HTTP_200_OK)

        def fetchForAdmin(request):
            comments = Comments.objects.all()
            serializer = CommentSerializer(comments,many=True)
            return Response(serializer.data,status = status.HTTP_200_OK)

        if request.user.is_staff:
            return fetchForAdmin(request)
        else:
            return fetchForUser(request)


    def post(self,request):

        serializer = CommentSerializer(data=request.data)
        movie = Movie.objects.get(pk=request.data.get('movie'))

        if serializer.is_valid():
            serializer.save(user = request.user)
            return Response({"detail":f"{request.user.username} commented on {movie.title}"},status=status.HTTP_201_CREATED)
        
        return Response(serializer.errors,status=status.HTTP_400_BAD_REQUEST)


class CommentUpdateDeleteView(APIView):
    
    permission_classes = [IsAuthenticated]

    def delete(self,request,id):

        comment = get_object_or_404(Comments,pk=id)

        def asUser(request):
            if comment.user == request.user:
                comment.delete()
                return Response({"details":f"Comment has been revomed by {comment.user.username}"},   
                                status=status.HTTP_204_NO_CONTENT)
            else:
                return Response({"details":"You do not have permission to perform this action."},
                                status=status.HTTP_403_FORBIDDEN)
       
        def asAdmin(request):
            comment.delete()
            return Response(status=status.HTTP_204_NO_CONTENT)

        if request.user.is_staff == True:
            return asAdmin(request)
        else:
            return asUser(request)

    def put(self,request,id):

        if request.user.is_staff:
            return Response("Admin has no rights to alter the comments of users",
                            status=status.HTTP_403_FORBIDDEN)

        comment = get_object_or_404(Comments,pk=id)
        serializer = CommentSerializer(comment,data=request.data)
        if serializer.is_valid():
            if comment.user == request.user:
                serializer.save()
                return Response({"details":f"Comment has been updated by {comment.user.username}"},status=status.HTTP_200_OK)
            else:
                return Response({"details":"You do not have permission to perform this action."},status=status.HTTP_403_FORBIDDEN)
                
        return Response(serializer.errors,status=status.HTTP_400_BAD_REQUEST)
