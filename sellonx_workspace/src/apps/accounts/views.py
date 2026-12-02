from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.shortcuts import redirect, render
from django import forms
from .models import Address, User


class RegisterForm(UserCreationForm):
    class Meta:
        model = User
        fields = ("username", "email", "company_name", "country", "phone", "tax_id")


class AddressForm(forms.ModelForm):
    class Meta:
        model = Address
        exclude = ("user",)


def register(request):
    form = RegisterForm(request.POST or None)
    if form.is_valid():
        login(request, form.save())
        return redirect("core:home")
    return render(request, "accounts/register.html", {"form": form})


@login_required
def addresses(request):
    form = AddressForm(request.POST or None)
    if form.is_valid():
        a = form.save(commit=False)
        a.user = request.user
        a.save()
        return redirect("accounts:addresses")
    return render(request, "accounts/addresses.html",
                  {"form": form, "addresses": request.user.addresses.all()})