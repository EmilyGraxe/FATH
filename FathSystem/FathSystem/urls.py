"""
URL configuration for FathSystem project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from django.contrib.auth import views as auth_views
from Home.staff_forms import StaffAuthenticationForm

admin.site.login_template = "registration/login.html"
admin.site.login_form = StaffAuthenticationForm

urlpatterns = [
    path("", include("propertyM.public_urls")),
    path(
        "staff/sign-in/",
        auth_views.LoginView.as_view(
            template_name="registration/login.html",
            authentication_form=StaffAuthenticationForm,
        ),
        name="staff-login",
    ),
    path("staff/sign-out/", auth_views.LogoutView.as_view(), name="staff-logout"),
    path("staff/console/", admin.site.urls),
    path("staff/", include("Home.urls")),
]
