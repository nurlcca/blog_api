from django.urls import path
from .views import (
    RegisterAPIView,
    LoginAPIView,
    PostListCreateAPIView,
    PostDetailAPIView,
    CommentListCreateAPIView,
)

urlpatterns = [
    path('register/', RegisterAPIView.as_view()),
    path('login/', LoginAPIView.as_view()),

    path('', PostListCreateAPIView.as_view()),
    path('<int:pk>/', PostDetailAPIView.as_view()),
    path('<int:id>/comments/', CommentListCreateAPIView.as_view()),
]