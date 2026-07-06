# pyrefly: ignore [missing-import]
from django.urls import path
from . import views
# pyrefly: ignore [missing-import]

urlpatterns = [
    path('movies/',views.MovieView.as_view()),
    path('movie/<int:pk>',views.MovieDetailView.as_view()),
    path('users/',views.UserView.as_view()),
    path('register/',views.RegisterView.as_view()),
    path('logout/',views.LogoutView.as_view()),
    path('login/',views.LoginView.as_view()),
    path('comments/',views.CommentListView.as_view()),
    path('comment/<int:id>/',views.CommentUpdateDeleteView.as_view())
]