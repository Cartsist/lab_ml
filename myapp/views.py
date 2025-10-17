import json

from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.exceptions import ValidationError
from django.http import JsonResponse
from django.shortcuts import render
from django.views import View

from .models import UserToken


class Index(LoginRequiredMixin, View):
    def get(self, request):
        user = request.user
        user_tokens = user.tokens.all()
        return render(request, "myapp/index.html", {"user_tokens": user_tokens})
    def post(self, request):
        data = json.loads(request.body.decode("utf-8"))
        if "token_name" not in data.keys():
            JsonResponse({"errors": "Bad request"}, status=400)
        token_name = data["token_name"]
        user = request.user
        new_token = UserToken(
            user=user,
            name=token_name,
        )
        try:
            new_token.full_clean()
            new_token.save()
            return JsonResponse(
                {
                    "token_name": new_token.name,
                    "token": new_token.token,
                },
                status=200,
            )
        except ValidationError as e:
            return JsonResponse({"detail": e.messages}, status=400)