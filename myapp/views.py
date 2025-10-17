# myapp/views.py
import json
import re
import pickle
import os

from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.exceptions import ValidationError
from django.http import JsonResponse
from django.shortcuts import render
from django.views import View
from django.conf import settings

from .models import Review


class Index(LoginRequiredMixin, View):
    """Главная страница с формой отзыва и списком всех отзывов"""
    
    def get(self, request):
        user = request.user
        reviews = Review.objects.all()
        return render(request, "myapp/index.html", {"reviews": reviews})
    
    def post(self, request):
        """Создание нового отзыва с классификацией через SVM"""
        try:
            data = json.loads(request.body.decode("utf-8"))
            
            if "review_text" not in data.keys():
                return JsonResponse({"errors": "Bad request"}, status=400)
            
            review_text = data["review_text"].strip()
            
            if not review_text:
                return JsonResponse({"errors": "Отзыв не может быть пустым"}, status=400)
            
            # Загружаем модель и векторизатор
            model_path = os.path.join(settings.BASE_DIR, 'ml_models', 'svm_model.pkl')
            vectorizer_path = os.path.join(settings.BASE_DIR, 'ml_models', 'vectorizer.pkl')
            
            with open(model_path, 'rb') as f:
                model = pickle.load(f)
            
            with open(vectorizer_path, 'rb') as f:
                vectorizer = pickle.load(f)
            
            # Предобработка текста
            preprocessed_text = self.preprocess(review_text)
            
            # Векторизация
            vectorized_text = vectorizer.transform([preprocessed_text])
            
            # Предсказание
            prediction = model.predict(vectorized_text)
            sentiment = bool(prediction)  # 0 -> False (негативный), 1 -> True (позитивный)
            
            # Создаем новый отзыв
            user = request.user
            new_review = Review(
                user=user,
                text=review_text,
                sentiment=sentiment,
            )
            
            new_review.full_clean()
            new_review.save()
            
            return JsonResponse(
                {
                    "id": new_review.id,
                    "user": new_review.user.username,
                    "text": new_review.text,
                    "sentiment": new_review.sentiment,
                    "created_at": new_review.created_at.strftime('%Y-%m-%d %H:%M:%S'),
                },
                status=200,
            )
            
        except FileNotFoundError:
            return JsonResponse(
                {"errors": "Модель машинного обучения не найдена"}, 
                status=500
            )
        except ValidationError as e:
            return JsonResponse({"errors": e.messages}, status=400)
        except Exception as e:
            return JsonResponse({"errors": str(e)}, status=500)
    
    def delete(self, request):
        """Удаление отзыва"""
        try:
            data = json.loads(request.body.decode("utf-8"))
            
            if "review_id" not in data.keys():
                return JsonResponse({"errors": "Bad request"}, status=400)
            
            review_id = data["review_id"]
            
            try:
                review = Review.objects.get(id=review_id)
                
                # Проверяем, что пользователь удаляет свой отзыв
                if review.user != request.user:
                    return JsonResponse(
                        {"errors": "Вы можете удалять только свои отзывы"}, 
                        status=403
                    )
                
                review.delete()
                return JsonResponse({"success": True}, status=200)
                
            except Review.DoesNotExist:
                return JsonResponse({"errors": "Отзыв не найден"}, status=404)
                
        except Exception as e:
            return JsonResponse({"errors": str(e)}, status=500)
    
    @staticmethod
    def preprocess(text):
        """Предобработка текста (удаление HTML тегов и URL)"""
        removed_html = re.sub(r'<.*?>', '', text)
        removed_url = re.sub(r'https?://\S+|www\.\S+', '', removed_html)
        return removed_url
