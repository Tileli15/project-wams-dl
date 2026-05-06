from django.shortcuts import render

def contact_support(request):
    return render(request, 'support/contact_support.html')