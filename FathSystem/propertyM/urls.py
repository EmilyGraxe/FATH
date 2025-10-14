from . import views
from django.urls import path,include

app_name='propertyM'
urlpatterns=[
path('',views.buildingList, name='buildings'),
path('bRegister',views.buildingRegister, name='buildingRegister'),
path('unitRegister',views.unitRegister, name='unitRegister'),
path('tenantRegister',views.tenantRegister, name='tenantRegister'),
path('ownerRegister',views.ownerRegister, name='ownerRegister'),
path('rentPayment',views.rentPayment, name='rentPayment'),
path('expenses',views.expenses, name='expenses'),
path('get_blocks', views.get_blocks_by_building, name='get_blocks'),
path('get_building', views.get_building, name='get_building'),
path('get_unit', views.get_unit, name='get_unit'),
path('get_units_by_building', views.get_units_by_building, name='get_units_by_building'),
path('unitsList',views.unitsList, name='unitsList'),
path('tenantList',views.tenantList, name='tenantList'),
    ]