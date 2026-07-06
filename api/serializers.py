# pyrefly: ignore [missing-import]
from rest_framework import serializers
from .models import Movie,Comments,CustomUser

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = CustomUser
        fields = ['username','email']
        
class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True,required=True,min_length=6)

    class Meta:
        model = CustomUser
        fields = ['username','email','password']

    def create(self,validated_data):
        # create user method in custom user manager handles password hashing
        user = CustomUser.objects.create_user(
            username=validated_data['username'],
            email = validated_data['email'],
            password=validated_data['password']
        )

        return user


class CommentSerializer(serializers.ModelSerializer):
    user = serializers.ReadOnlyField(source='user.username')

    class Meta:
        model = Comments
        fields = "__all__"

class MovieSerializer(serializers.ModelSerializer):

    comments = CommentSerializer(many=True,read_only=True)

    class Meta:
        model = Movie
        fields = ['id','title','description','genre','comments']
    
    def to_representation(self,instance):
        response = super().to_representation(instance)
        response['Number of Comments'] = instance.comments.count()
        return response