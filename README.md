# Контрольная работа №3 🐝
**Дисциплина:** Технологии разработки серверных приложений  
**Семестр:** 4, 2025/2026

---

## Структура репозитория

```
.
├── app.py          # Точка входа – монтирует все задания
├── database.py     # SQLite-хелпер (Tasks 8.1, 8.2)
├── task_6_1.py     # Задание 6.1 – Basic Auth GET /login
├── task_6_2.py     # Задание 6.2 – Hashed passwords (passlib) /register /login
├── task_6_3.py     # Задание 6.3 – Docs по MODE (DEV/PROD)
├── task_6_4.py     # Задание 6.4 – JWT /login /protected_resource
├── task_6_5.py     # Задание 6.5 – JWT + /register + rate limiting (slowapi)
├── task_7_1.py     # Задание 7.1 – RBAC (admin/user/guest) + JWT
├── task_8_1.py     # Задание 8.1 – SQLite /register (raw SQL)
├── task_8_2.py     # Задание 8.2 – CRUD /todos (SQLite)
├── .env.example    # Шаблон переменных окружения
├── .gitignore
└── requirements.txt
```

---

## Установка и запуск

```bash
git clone <url> && cd <repo>
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# Создать .env из шаблона (для задания 6.3)
cp .env.example .env

# Запуск
uvicorn app:app --reload
```

Swagger: **http://127.0.0.1:8000/docs**

---

## Тестирование через curl

### Задание 6.1 – Basic Auth
```bash
# Успешный логин
curl -u admin:secret123 http://127.0.0.1:8000/task61/login

# Неверные данные → 401
curl -u admin:wrong http://127.0.0.1:8000/task61/login
```

### Задание 6.2 – Hashed passwords
```bash
curl -X POST http://127.0.0.1:8000/task62/register \
  -H "Content-Type: application/json" \
  -d '{"username":"user1","password":"correctpass"}'

curl -u user1:correctpass http://127.0.0.1:8000/task62/login
curl -u user1:wrongpass   http://127.0.0.1:8000/task62/login
```

### Задание 6.3 – Docs by MODE
```bash
# DEV (задаётся в .env)
curl -u admin:secret http://127.0.0.1:8000/task63/docs

# PROD → 404
MODE=PROD uvicorn task_6_3:app --reload
curl http://127.0.0.1:8000/docs
```

### Задание 6.4 – JWT
```bash
TOKEN=$(curl -s -X POST http://127.0.0.1:8000/task64/login \
  -H "Content-Type: application/json" \
  -d '{"username":"john_doe","password":"securepassword123"}' | python3 -c "import sys,json; print(json.load(sys.stdin)['access_token'])")

curl http://127.0.0.1:8000/task64/protected_resource \
  -H "Authorization: Bearer $TOKEN"
```

### Задание 6.5 – JWT + Rate Limiting
```bash
curl -X POST http://127.0.0.1:8000/task65/register \
  -H "Content-Type: application/json" \
  -d '{"username":"alice","password":"qwerty123"}'

TOKEN=$(curl -s -X POST http://127.0.0.1:8000/task65/login \
  -H "Content-Type: application/json" \
  -d '{"username":"alice","password":"qwerty123"}' | python3 -c "import sys,json; print(json.load(sys.stdin)['access_token'])")

curl http://127.0.0.1:8000/task65/protected_resource \
  -H "Authorization: Bearer $TOKEN"
```

### Задание 7.1 – RBAC
```bash
# Регистрация пользователей с разными ролями
curl -X POST http://127.0.0.1:8000/task71/register \
  -H "Content-Type: application/json" \
  -d '{"username":"myadmin","password":"pass","role":"admin"}'

# Логин
TOKEN=$(curl -s -X POST http://127.0.0.1:8000/task71/login \
  -H "Content-Type: application/json" \
  -d '{"username":"myadmin","password":"pass"}' | python3 -c "import sys,json; print(json.load(sys.stdin)['access_token'])")

# Admin-only: create resource
curl -X POST http://127.0.0.1:8000/task71/admin/resource \
  -H "Authorization: Bearer $TOKEN"

# Guest token (read-only)
GUEST=$(curl -s -X POST http://127.0.0.1:8000/task71/login \
  -H "Content-Type: application/json" \
  -d '{"username":"visitor","password":"guestpass"}' | python3 -c "import sys,json; print(json.load(sys.stdin)['access_token'])")

# Guest cannot create → 403
curl -X POST http://127.0.0.1:8000/task71/admin/resource \
  -H "Authorization: Bearer $GUEST"
```

### Задание 8.1 – SQLite Register
```bash
curl -X POST http://127.0.0.1:8000/task81/register \
  -H "Content-Type: application/json" \
  -d '{"username":"test_user","password":"12345"}'
```

### Задание 8.2 – CRUD Todos
```bash
# Создать
curl -X POST http://127.0.0.1:8000/task82/todos \
  -H "Content-Type: application/json" \
  -d '{"title":"Buy groceries","description":"Milk, eggs, bread"}'

# Получить
curl http://127.0.0.1:8000/task82/todos/1

# Обновить
curl -X PUT http://127.0.0.1:8000/task82/todos/1 \
  -H "Content-Type: application/json" \
  -d '{"completed":true}'

# Удалить
curl -X DELETE http://127.0.0.1:8000/task82/todos/1

# Список всех
curl http://127.0.0.1:8000/task82/todos
```
