from . import views
from django.urls import path,include

urlpatterns=[
path('',views.home_view, name='homepage'),
path('dashboard',views.dashboard, name='dashboard'),
path('dashboard1',views.dashboard1, name='dashboard1'),
path('calender', views.calender, name='calender'),
path('buildings/',include('propertyM.urls'))
    ]