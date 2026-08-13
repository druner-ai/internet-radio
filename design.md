# Internet Radio — UI Design Document

## 1. Обзор

Документ описывает дельту дизайна фронтенда интернет-радио: one-page layout без вертикальной прокрутки, PWA для iOS, светлая/тёмная тема и дизайн-токены.

## 2. Страницы и структура

Приложение — одностраничное (`index.html`). Корневой контейнер `.app` занимает весь viewport (`100dvh`) и запрещает прокрутку. Контент разбит на зоны:

- **Header** (`.app-header`) — логотип и кнопка переключения темы.
- **Main** (`.app-main`) — CSS Grid: слева панель станций, справа плеер.
- **Station Panel** (`.station-panel`) — поиск, фильтр жанра и прокручиваемый список станций.
- **Player Panel** (`.player-panel`) — текущий трек/станция, кнопки управления, громкость, переключатель битрейта.

## 3. Компоненты

### 3.1 Header
- `.app-logo` — название приложения.
- `#theme-toggle` — кнопка смены темы (иконка меняется через JS).

### 3.2 Station Panel
- `#station-search` — поле поиска по названию.
- `#genre-filter` — выпадающий список жанров.
- `#station-list` — прокручиваемый список (`role="list"`).
- `.station-item` — карточка станции. Активная станция получает класс `.is-active`.

### 3.3 Player Panel
- `#now-playing-title`, `#now-playing-genre` — информация о текущей станции.
- `#btn-play`, `#btn-stop` — кнопки управления воспроизведением.
- `#volume-slider` — ползунок громкости.
- `#quality-selector` — группа кнопок выбора битрейта. Кнопки помечены `data-bitrate`. Активное качество — `.is-active`.

## 4. Дизайн-токены

Все токены объявлены в `:root` и переопределяются в `[data-theme="dark"]`.

### Палитра (светлая тема)
- `--color-bg: #f5f5f7`
- `--color-surface: #ffffff`
- `--color-text: #1a1a2e`
- `--color-text-muted: #6b7280`
- `--color-primary: #6c63ff`
- `--color-primary-hover: #5a52d9`
- `--color-border: #e5e7eb`
- `--color-accent: #ff6584`

### Типографика
- `--font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif`
- `--font-size-sm: 0.875rem`
- `--font-size-base: 1rem`
- `--font-size-lg: 1.25rem`
- `--font-size-xl: 1.5rem`

### Отступы
- `--space-xs: 0.25rem`
- `--space-sm: 0.5rem`
- `--space-md: 1rem`
- `--space-lg: 1.5rem`
- `--space-xl: 2rem`

### Радиусы
- `--radius-sm: 4px`
- `--radius-md: 8px`
- `--radius-lg: 16px`
- `--radius-full: 9999px`

### Тени
- `--shadow-sm: 0 1px 2px rgba(0,0,0,0.05)`
- `--shadow-md: 0 4px 6px rgba(0,0,0,0.1)`

## 5. Состояния и взаимодействия

### Список станций
- **Loading**: `#station-list-loading` — спиннер и текст.
- **Empty**: `#station-list-empty` — сообщение «No stations found».
- **Error**: `#station-list-error` — сообщение об ошибке.
- **Hover**: `.station-item:hover` — рамка primary.
- **Active**: `.station-item.is-active` — фон primary, белый текст.
- **Focus**: `:focus-visible` — кольцо primary.

### Кнопки плеера
- **Default**: фон primary.
- **Hover**: `--color-primary-hover`.
- **Active**: `scale(0.96)`.
- **Disabled**: серый фон, `cursor: not-allowed`.
- **Playing**: `.is-playing` — фон accent.

### Переключатель качества
- **Default**: фон surface, рамка border.
- **Hover**: рамка primary.
- **Active**: `.is-active` — фон primary, белый текст.
- **Disabled**: opacity 0.5.

### Переключатель темы
- **Hover**: фон primary, белая иконка.
- **Active**: `scale(0.96)`.

## 6. Адаптивность

- **Desktop (>768px)**: две колонки, список слева, плеер справа (360px).
- **Mobile (<=768px)**: одна колонка, список сверху, плеер снизу в компактном горизонтальном виде.
- **Small mobile (<=360px)**: уменьшенные отступы и размеры кнопок для iPhone SE.

## 7. PWA

- `manifest.json` отдаёт метаданные: `name`, `short_name`, `start_url`, `display: standalone`, иконки.
- В `index.html` добавлены:
  - `<link rel="manifest" href="/manifest.json">`
  - `<link rel="apple-touch-icon" href="/icon-192.png">`
  - `<meta name="apple-mobile-web-app-capable" content="yes">`
  - `<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">`
  - `<meta name="theme-color" content="#6c63ff">`
- Необходимо добавить в `static/` файлы иконок: `icon-192.png` (192×192) и `icon-512.png` (512×512).
- Для отдачи `manifest.json` с `Content-Type: application/manifest+json` на бэкенде требуется отдельный маршрут (см. спеку).

## 8. Темы

- Тема задаётся атрибутом `data-theme` на `<html>`: `light` или `dark`.
- По умолчанию в разметке `data-theme="light"`.
- JS читает сохранённую тему из `localStorage` (ключ `radio:theme`) или определяет через `prefers-color-scheme`.
- Переключатель `#theme-toggle` меняет атрибут и сохраняет выбор.

## 9. Примечания для разработчика

- Все интерактивные элементы имеют `id` или классы для навешивания обработчиков.
- JS-логика (рендер списка, фильтрация, воспроизведение, темы) реализуется в `app.js`, `audio.js`, `storage.js`.
- `storage.js` должен содержать функции `getTheme()` / `setTheme(theme)`.
- Не изменять классы и структуру разметки — только дополнять логику.
