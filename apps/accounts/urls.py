from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name="index"),
    path('login/', views.login_view, name="login"),
    path("admin-dashboard/", views.admin_dashboard, name="admin_dashboard"),
    path('logout/', views.logout_view, name="logout"),
    path('no-permission/', views.no_permission, name="no_permission"),
]