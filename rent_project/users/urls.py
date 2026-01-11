from django.urls import path
from .views import RegisterView, LoginView, LogoutView

urlpatterns = [
    # API для регистрации пользователя
    path('register/', RegisterView.as_view(), name='register'),

    # API для входа в систему
    path('login/', LoginView.as_view(), name='login'),

    # API для выхода из системы
    path('logout/', LogoutView.as_view(), name='logout'),
]