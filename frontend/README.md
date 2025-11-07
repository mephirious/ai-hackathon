# AstanaWalk AI - React Frontend

Современное React-приложение с RAG-системой для персонализированных рекомендаций по Астане.

## Установка

```bash
cd frontend
npm install
```

## Настройка

Создайте файл `.env.local` в папке `frontend`:

```
VITE_GEOAPIFY_API_KEY=your_api_key_here
```

## Запуск

```bash
npm run dev
```

Приложение откроется на `http://localhost:3000`

## Сборка

```bash
npm run build
```

## Особенности

- 🎨 Современный UI с анимациями (Framer Motion)
- 🗺️ Интерактивная карта (Leaflet)
- ⚡ Skeleton Loader для плавной загрузки
- 📱 Mobile-First дизайн
- 🎯 Продвинутый RAG с семантическим поиском
- 🔍 Фильтры по времени, контексту пользователя

## Архитектура

- `src/components/` - React компоненты
- `src/services/` - API клиент
- Glassmorphism дизайн
- Адаптивная сетка

