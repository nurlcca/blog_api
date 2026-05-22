from django.contrib.auth.models import User
from rest_framework import generics, permissions
from rest_framework.authtoken.views import ObtainAuthToken
from rest_framework.authtoken.models import Token
from rest_framework.response import Response

from .models import Post, Comment
from .serializers import RegisterSerializer, PostSerializer, CommentSerializer
from .permissions import IsAuthorOrReadOnly


class RegisterAPIView(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = RegisterSerializer
    permission_classes = [permissions.AllowAny]


class LoginAPIView(ObtainAuthToken):
    def post(self, request, *args, **kwargs):
        response = super().post(request, *args, **kwargs)
        token = Token.objects.get(key=response.data["token"])

        return Response(
            {
                "token": token.key,
                "user_id": token.user_id,
                "username": token.user.username,
            }
        )


class PostListCreateAPIView(generics.ListCreateAPIView):
    serializer_class = PostSerializer

    def get_permissions(self):
        if self.request.method == "POST":
            return [permissions.IsAuthenticated()]
        return [permissions.AllowAny()]

    def get_queryset(self):
        if self.request.user.is_authenticated:
            return Post.objects.all().order_by("-created_at")

        return Post.objects.filter(is_published=True).order_by("-created_at")

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)


class PostDetailAPIView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = PostSerializer
    permission_classes = [IsAuthorOrReadOnly]

    def get_queryset(self):
        if self.request.user.is_authenticated:
            return Post.objects.all()

        return Post.objects.filter(is_published=True)


class CommentListCreateAPIView(generics.ListCreateAPIView):
    serializer_class = CommentSerializer

    def get_permissions(self):
        if self.request.method == "POST":
            return [permissions.IsAuthenticated()]
        return [permissions.AllowAny()]

    def get_queryset(self):
        post_id = self.kwargs["id"]
        return Comment.objects.filter(post_id=post_id, is_approved=True).order_by(
            "-created_at"
        )

    def perform_create(self, serializer):
        post_id = self.kwargs["id"]
        post = Post.objects.get(id=post_id)
        serializer.save(author=self.request.user, post=post)
