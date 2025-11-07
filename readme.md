# AstanaWalk AI

Производственное React-приложение с продвинутым RAG-пайплайном для **персонализированных рекомендаций** по Астане.

---

## Быстрый старт

### Backend (Python/FastAPI)

1.  **Скачайте POI датасет**
    * **Ссылка:** [gis.csv](gis.csv_download_link)
    * Сохраните файл в папку проекта: `hack/data/gis.csv`
    
2.  **Подготовьте среду**
    ```bash
    # Установите зависимости
    pip install -r requirements.txt
    
    # Подготовьте Ollama, скачав модель
    ollama pull gemma2:2b
    ```

3.  **Конфигурация**
    * Создайте файл `.env` в корне проекта со следующим содержимым:
        ```env
        GEOAPIFY_API_KEY=your_key_here
        ```

4.  **Запуск API**
    ```bash
    python api_enhanced.py
    ```
    API будет доступен на `http://127.0.0.1:8080`

---

### Frontend (React/Vite)

1.  **Установка**
    ```bash
    cd frontend
    npm install
    ```

2.  **Конфигурация**
    * Создайте файл `.env.local` внутри папки `frontend` со следующим содержимым:
        ```env
        VITE_GEOAPIFY_API_KEY=your_key_here
        ```

3.  **Запуск dev-сервера**
    ```bash
    npm run dev
    ```
    Приложение откроется на `http://localhost:3000`

---

## Структура проекта

````

hack/
├── api\_enhanced.py          \# Улучшенный FastAPI endpoint
├── rag\_pipeline\_enhanced.py \# Продвинутый RAG с multi-criteria retrieval
├── utils.py                 \# Утилиты для работы с данными
├── data/
│   └── gis.csv             \# POI данные (скачайте перед запуском\!)
├── frontend/
│   ├── src/
│   │   ├── components/     \# React компоненты
│   │   ├── services/       \# API клиент
│   │   └── App.jsx         \# Главный компонент
│   ├── package.json
│   └── vite.config.js
└── requirements.txt

````

---

## Новые возможности

### Backend
* **Multi-criteria retrieval** (гео + семантика + метаданные)
* **JSON-ответы** с source tagging
* Фильтрация только по **Астане**
* Поддержка **контекста пользователя** (`турист`/`местный`/`с детьми`/`деловой`)
* Бюджет времени (`time_budget_min`)

### Frontend
* Современный React с **Vite**
* **Glassmorphism** UI
* Интерактивная карта (**Leaflet**)
* **Анимации** (**Framer Motion**)
* Skeleton Loader
* **Mobile-First** дизайн
* Recommendation Cards с метками источников

---

## API Endpoints

### POST /recommend

**Request:**

```json
{
  "query": "кофе с розетками",
  "user_location": [51.1287, 71.4304],
  "max_distance_km": 3.0,
  "time_budget_min": 60,
  "user_context": "tourist",
  "categories": ["кафе", "кофейня"]
}
````

**Response:**

```json
{
  "recommendations": [
    {
      "poi_name": "CoffeeNOVA",
      "distance_km": 0.1,
      "walk_time_min": 1,
      "motivation": "Ближайшее кафе с розетками",
      "plan_of_action": "Зайдите и закажите латте у окна",
      "estimated_visit_min": 45,
      "sources": ["Source: POI Data Астаны"]
    }
  ],
  "nearby_poi": [...],
  "user_location": [51.1287, 71.4304],
  "query_confidence": "high"
}
```

-----

## Технологии

### Backend:

  * FastAPI
  * LangChain
  * ChromaDB
  * Ollama (gemma2:2b)

### Frontend:

  * React 18
  * Vite
  * Framer Motion
  * Leaflet
  * Axios

-----

## Примечания

  * RAG использует комбинацию геопространственного и семантического поиска
  * Все рекомендации маркируются источниками для прозрачности
  * Карта показывает маркеры рекомендованных POI и текущую локацию
  * Анимации оптимизированы для производительности (≤300ms)
  * **Перед запуском обязательно скачайте `data/gis.csv` по ссылке выше**
