# imports
from django.views.generic import View
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login
from django.contrib import messages

# models
from users.models import User


class HomeView(View):
    def get(self, request, *args, **kwargs):
        context = {}
        return render(request, "pages/home.html", context=context)
