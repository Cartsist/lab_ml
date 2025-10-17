# train_model_from_notebook.py
# Полный код из main.ipynb + сохранение модели

from sklearn.feature_extraction.text import CountVectorizer
from sklearn.metrics import classification_report
from sklearn.svm import LinearSVC
import re
import pandas as pd
from sklearn.model_selection import train_test_split
import kagglehub
import pickle
import os

print("=" * 80)
print("ОБУЧЕНИЕ SVM МОДЕЛИ ДЛЯ КЛАССИФИКАЦИИ ОТЗЫВОВ")
print("=" * 80)

# Шаг 1: Загрузка датасета
print("\n[1/6] Загрузка датасета IMDB...")
path = kagglehub.dataset_download("lakshmi25npathi/imdb-dataset-of-50k-movie-reviews")
print(f"✓ Датасет загружен: {path}")

# Шаг 2: Предобработка
print("\n[2/6] Предобработка текста...")
def preprocess(text):
    """Удаление HTML тегов и URL"""
    removed_html = re.sub(r'<.*?>', '', text)
    removed_url = re.sub(r'https?://\S+|www\.\S+', '', removed_html)
    return removed_url

df = pd.read_csv(f"{path}/IMDB Dataset.csv")
X = df["review"].apply(preprocess).to_numpy()
y = df["sentiment"].map({"positive": 1, "negative": 0}).to_numpy()

print(f"✓ Обработано {len(X)} отзывов")
print(f"  Позитивных: {sum(y)}")
print(f"  Негативных: {len(y) - sum(y)}")

# Шаг 3: Разделение на train/test
print("\n[3/6] Разделение на train/test...")
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)
print(f"✓ Train: {len(X_train)}, Test: {len(X_test)}")

# Шаг 4: Векторизация
print("\n[4/6] Векторизация текста...")
vectorizer = CountVectorizer(token_pattern=r'\b[a-zA-Z]+\b', max_features=5000)
X_train_vec = vectorizer.fit_transform(X_train)
X_test_vec = vectorizer.transform(X_test)
print(f"✓ Использовано {len(vectorizer.vocabulary_)} признаков")

# Шаг 5: Обучение модели
print("\n[5/6] Обучение SVM модели...")
sk_svm = LinearSVC(C=0.001, random_state=42, max_iter=2000)
sk_svm.fit(X_train_vec, y_train)
print("✓ Модель обучена!")

# Оценка на тесте
print("\nОценка на тестовых данных:")
pred = sk_svm.predict(X_test_vec)
print(classification_report(y_test, pred, target_names=['Негативный', 'Позитивный']))

# Шаг 6: Сохранение модели
print("\n[6/6] Сохранение модели...")
os.makedirs('ml_models', exist_ok=True)

with open('ml_models/svm_model.pkl', 'wb') as f:
    pickle.dump(sk_svm, f)
print("✓ Модель сохранена: ml_models/svm_model.pkl")

with open('ml_models/vectorizer.pkl', 'wb') as f:
    pickle.dump(vectorizer, f)
print("✓ Векторизатор сохранён: ml_models/vectorizer.pkl")

# Проверка загрузки
print("\nПроверка загрузки модели...")
with open('ml_models/svm_model.pkl', 'rb') as f:
    loaded_model = pickle.load(f)
    
with open('ml_models/vectorizer.pkl', 'rb') as f:
    loaded_vectorizer = pickle.load(f)

# Тестирование
print("\nТестирование модели:")
test_cases = [
    "This movie is absolutely fantastic! A masterpiece!",
    "Terrible waste of time. Boring and poorly made.",
    "Not bad, but could be better.",
]

for text in test_cases:
    preprocessed = preprocess(text)
    vectorized = loaded_vectorizer.transform([preprocessed])
    prediction = loaded_model.predict(vectorized)
    sentiment = "😊 ПОЗИТИВНЫЙ" if prediction == 1 else "😞 НЕГАТИВНЫЙ"
    print(f"\nОтзыв: {text}")
    print(f"Результат: {sentiment}")

print("\n" + "=" * 80)
print("✅ ГОТОВО! Модель готова к использованию в Django приложении")
print("=" * 80)
