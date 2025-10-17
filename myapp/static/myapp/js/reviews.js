// myapp/static/myapp/js/reviews.js

// Подсчет символов
const reviewText = document.getElementById('review-text');
const charCount = document.getElementById('char-count');

reviewText.addEventListener('input', () => {
  charCount.textContent = reviewText.value.length;
});

// Отправка отзыва
document.getElementById('submit-review-btn').addEventListener('click', submitReview);

function submitReview() {
  const reviewTextValue = reviewText.value.trim();
  
  if (!reviewTextValue) {
    showError('Пожалуйста, напишите отзыв');
    return;
  }
  
  hideError();
  
  fetch(indexUrl, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'X-CSRFToken': token,
    },
    body: JSON.stringify({
      review_text: reviewTextValue,
    }),
  })
    .then(response => {
      if (!response.ok) {
        return response.json().then(data => {
          throw new Error(data.errors || 'Ошибка сервера');
        });
      }
      return response.json();
    })
    .then(data => {
      // Добавляем новый отзыв на страницу
      addReviewToPage(data);
      // Очищаем форму
      reviewText.value = '';
      charCount.textContent = '0';
      // Показываем уведомление
      showNotification('Отзыв успешно добавлен!');
    })
    .catch(error => {
      console.error('Ошибка:', error);
      showError(error.message);
    });
}

// Удаление отзыва
document.querySelectorAll('.delete-btn').forEach(button => {
  button.addEventListener('click', function() {
    const reviewId = this.getAttribute('data-review-id');
    deleteReview(reviewId);
  });
});

function deleteReview(reviewId) {
  if (!confirm('Вы уверены, что хотите удалить этот отзыв?')) {
    return;
  }
  
  fetch(indexUrl, {
    method: 'DELETE',
    headers: {
      'Content-Type': 'application/json',
      'X-CSRFToken': token,
    },
    body: JSON.stringify({
      review_id: reviewId,
    }),
  })
    .then(response => {
      if (!response.ok) {
        return response.json().then(data => {
          throw new Error(data.errors || 'Ошибка удаления');
        });
      }
      return response.json();
    })
    .then(() => {
      // Удаляем элемент со страницы
      const reviewElement = document.querySelector(`[data-review-id="${reviewId}"]`);
      if (reviewElement) {
        reviewElement.style.animation = 'fadeOut 0.3s ease';
        setTimeout(() => {
          reviewElement.remove();
          updateReviewsCount();
        }, 300);
      }
      showNotification('Отзыв удален');
    })
    .catch(error => {
      console.error('Ошибка:', error);
      alert(error.message);
    });
}

// Добавление отзыва на страницу
function addReviewToPage(reviewData) {
  const reviewsList = document.getElementById('reviewsList');
  const noReviews = reviewsList.querySelector('.no-reviews');
  
  if (noReviews) {
    noReviews.remove();
  }
  
  const reviewElement = createReviewElement(reviewData);
  
  // Вставляем после заголовка
  const title = reviewsList.querySelector('h3');
  title.insertAdjacentHTML('afterend', reviewElement);
  
  // Обновляем счетчик
  updateReviewsCount();
  
  // Добавляем обработчик для кнопки удаления
  const newReview = reviewsList.querySelector(`[data-review-id="${reviewData.id}"]`);
  const deleteBtn = newReview.querySelector('.delete-btn');
  if (deleteBtn) {
    deleteBtn.addEventListener('click', function() {
      deleteReview(reviewData.id);
    });
  }
}

// Создание HTML элемента отзыва
function createReviewElement(data) {
  const sentimentClass = data.sentiment ? 'positive' : 'negative';
  const badgeClass = data.sentiment ? 'positive-badge' : 'negative-badge';
  const sentimentText = data.sentiment ? '😊 Позитивный отзыв' : '😞 Негативный отзыв';
  
  return `
    <div class="review ${sentimentClass}" data-review-id="${data.id}" style="animation: fadeIn 0.5s ease;">
      <div class="review-header">
        <span class="review-user">${data.user}</span>
        <span class="review-date">${formatDate(data.created_at)}</span>
      </div>
      <div class="review-body">
        <p class="review-text">${escapeHtml(data.text)}</p>
      </div>
      <div class="review-footer">
        <span class="sentiment-badge ${badgeClass}">
          ${sentimentText}
        </span>
        <button class="delete-btn" data-review-id="${data.id}">Удалить</button>
      </div>
    </div>
  `;
}

// Обновление счетчика отзывов
function updateReviewsCount() {
  const reviewsList = document.getElementById('reviewsList');
  const reviews = reviewsList.querySelectorAll('.review');
  const title = reviewsList.querySelector('h3');
  title.textContent = `Все отзывы (${reviews.length})`;
}

// Форматирование даты
function formatDate(dateString) {
  const date = new Date(dateString);
  const day = String(date.getDate()).padStart(2, '0');
  const month = String(date.getMonth() + 1).padStart(2, '0');
  const year = date.getFullYear();
  const hours = String(date.getHours()).padStart(2, '0');
  const minutes = String(date.getMinutes()).padStart(2, '0');
  return `${day}.${month}.${year} ${hours}:${minutes}`;
}

// Экранирование HTML
function escapeHtml(text) {
  const div = document.createElement('div');
  div.textContent = text;
  return div.innerHTML;
}

// Показать ошибку
function showError(message) {
  const errorElement = document.getElementById('review-error');
  errorElement.textContent = message;
  errorElement.classList.add('visible');
}

// Скрыть ошибку
function hideError() {
  const errorElement = document.getElementById('review-error');
  errorElement.classList.remove('visible');
}

// Показать уведомление
function showNotification(message) {
  const notification = document.createElement('div');
  notification.className = 'notification';
  notification.textContent = message;
  notification.style.cssText = `
    position: fixed;
    top: 20px;
    right: 20px;
    background: #4caf50;
    color: white;
    padding: 15px 25px;
    border-radius: 8px;
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.2);
    z-index: 1000;
    animation: slideIn 0.3s ease;
  `;
  
  document.body.appendChild(notification);
  
  setTimeout(() => {
    notification.style.animation = 'slideOut 0.3s ease';
    setTimeout(() => notification.remove(), 300);
  }, 3000);
}

// Добавляем CSS анимации
const style = document.createElement('style');
style.textContent = `
  @keyframes fadeIn {
    from {
      opacity: 0;
      transform: translateY(-10px);
    }
    to {
      opacity: 1;
      transform: translateY(0);
    }
  }
  
  @keyframes fadeOut {
    from {
      opacity: 1;
      transform: scale(1);
    }
    to {
      opacity: 0;
      transform: scale(0.95);
    }
  }
  
  @keyframes slideIn {
    from {
      transform: translateX(400px);
      opacity: 0;
    }
    to {
      transform: translateX(0);
      opacity: 1;
    }
  }
  
  @keyframes slideOut {
    from {
      transform: translateX(0);
      opacity: 1;
    }
    to {
      transform: translateX(400px);
      opacity: 0;
    }
  }
`;
document.head.appendChild(style);
