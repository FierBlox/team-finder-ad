# Team Finder

## Описание

Платформа для поиска команды и управления проектами. Позволяет создавать профили, указывать навыки, публиковать проекты и присоединяться к разработке.

## Требования

* Python 3.11
* Django 5.2
* PostgreSQL 16 (поднимается в контейнере)
* Docker и Docker Compose

## Запуск

1. Клонируйте репозиторий:

```bash
   git clone https://github.com/FierBlox/team-finder-ad
   ```

2. Перейдите в папку проекта:

```bash
   cd team-finder-ad
   ```

3. Создайте файл `.env` в корне проекта (образец — `.env\_example`). Обязательные переменные:

```
   DJANGO\_SECRET\_KEY=django-insecure-change-me
   POSTGRES\_DB=teamfinder
   POSTGRES\_PASSWORD=postgres
   ```

   Остальные переменные (`DEBUG`, `DJANGO\_ALLOWED\_HOSTS`, `POSTGRES\_USER`, `POSTGRES\_HOST`, `POSTGRES\_PORT`) необязательны: у них есть значения по умолчанию.

4. Запустите контейнеры:

```bash
   docker compose up --build -d
   ```

5. Примените миграции:

```bash
   docker compose exec web python manage.py migrate
   ```

6. Загрузите тестовые данные:

```bash
   docker compose exec web python manage.py loaddata fixtures/skills.json fixtures/users.json fixtures/projects.json fixtures/user\_skills.json
   ```

7. Установите пароли для тестовых аккаунтов:

```bash
   docker compose exec web python manage.py shell -c "from django.contrib.auth import get\_user\_model; User = get\_user\_model(); \[u.set\_password('password123') or u.save() for u in User.objects.filter(email\_\_in=\['alice@test.com', 'bob@test.com', 'carol@test.com'])]"
   ```

Сайт будет доступен по адресу [http://localhost:8000/](http://localhost:8000/).

## Тестовые аккаунты

* alice@test.com / password123
* bob@test.com / password123
* carol@test.com / password123

## Администрирование

[Панель управления](http://localhost:8000/admin/)

Создание администратора:

```bash
docker compose exec web python manage.py createsuperuser
```

## Структура проекта

* `users/` — профили, навыки, аутентификация
* `projects/` — проекты, участники, статусы
* `team\_finder/` — настройки проекта и общие утилиты
* `fixtures/` — тестовые данные
* `templates/` — HTML-шаблоны
* `static/` — CSS, JS, изображения
* `docker-compose.yml` — конфигурация контейнеров
* `Dockerfile` — образ приложения

## Автор

Козлов А.М., https://github.com/FierBlox

