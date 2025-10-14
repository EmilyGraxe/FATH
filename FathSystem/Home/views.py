from django.shortcuts import render,redirect
from django.http import HttpResponse

# Create your views here.
def home_view(request):
      return render(request,'registration/login.html')

def dashboard(request):
      return render(request,'saas/layouts-vertical.html')

def dashboard1(request):
      return render(request,'saas/index.html')
def calender(request):
      return render(request, 'saas/apps-calendar.html')