from django.shortcuts import render
from django.contrib.admin.views.decorators import staff_member_required

# Create your views here.
def home_view(request):
      return render(request, 'marketplace/home.html')

@staff_member_required(login_url="staff-login")
def dashboard(request):
      return render(request,'saas/layouts-vertical.html')

@staff_member_required(login_url="staff-login")
def dashboard1(request):
      return render(request,'saas/index.html')

@staff_member_required(login_url="staff-login")
def calender(request):
      return render(request, 'saas/apps-calendar.html')