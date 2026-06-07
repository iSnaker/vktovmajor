# Товарищ Майор 🫡

Бот для ВКонтакте, который меланхолично фиксирует всё, что ему говорят.  
Призывается в беседе через `@tovmajor`, отвечает в ироничном бюрократическом стиле — с поддержкой AI через [Ollama](https://ollama.com).

> «Ваше сообщение получено. Занесено в протокол №347/26. Хорошего дня, гражданин.»

---

## Требования

| Инструмент | Назначение |
|---|---|
| [Docker Desktop](https://www.docker.com/products/docker-desktop/) | Запуск бота в контейнере |
| [Ollama](https://ollama.com) | Локальная LLM для генерации ответов |

Python устанавливать не нужно — всё работает внутри Docker.

---

## Быстрый старт

### 1. Установить и запустить Ollama

1. Скачать и установить [Ollama](https://ollama.com/download)
2. Запустить сервер (он работает в фоне после установки) и загрузить модель:

```bash
ollama pull llama3
```

> По умолчанию бот использует модель `llama3`. Можно поменять через `OLLAMA_MODEL` в `.env`.  
> Ollama должна быть доступна по адресу `http://localhost:11434` — это стандартный порт после установки.

---

### 2. Создать сообщество VK

1. Зайти на [vk.com/groups](https://vk.com/groups) → **Создать сообщество**
2. Тип: **Публичная страница** или **Группа** (не важно)
3. Название: **Товарищ Майор**, короткий адрес: `tovmajor`
4. **Управление → Сообщения** — включить
5. **Управление → Работа с API → Long Poll API** — включить, версия **5.131+**
6. **Управление → Работа с API → Ключи доступа** — создать ключ, дать разрешение на **сообщения**
7. В **Long Poll API → Типы событий** отметить: `Входящее сообщение`

---

### 3. Настроить конфиг

```bash
cp .env.example .env
```

Открыть `.env` и вставить реальные значения:

```env
VK_TOKEN=vk1.a.ВАШ_ТОКЕН
VK_GROUP_ID=ВАШ_ID_СООБЩЕСТВА

# Опционально — если хочется другую модель или внешний Ollama-сервер:
# OLLAMA_MODEL=llama3
# OLLAMA_URL=http://host.docker.internal:11434
```

**ID сообщества** — цифры из адреса `vk.com/clubXXXXXX`.

---

### 4. Запустить

```bash
docker compose up --build -d
```

Проверить логи:

```bash
docker compose logs -f
```

В логах должно появиться:
```
Товарищ Майор заступил на дежурство.
```

Остановить:

```bash
docker compose down
```

---

## Как использовать в беседе

1. Добавить бота (сообщество) в беседу
2. Упомянуть: `@tovmajor расскажи про котиков`
3. Получить ответ вида: *«Запрос о котиках принят. Передан в отдел по работе с животными. Наши специалисты уже в деле.»*

Бот также отвечает на личные сообщения сообществу.

---

## Переменные окружения

| Переменная | По умолчанию | Описание |
|---|---|---|
| `VK_TOKEN` | — | Токен сообщества VK (обязательно) |
| `VK_GROUP_ID` | — | ID сообщества VK (обязательно) |
| `OLLAMA_URL` | `http://host.docker.internal:11434` | Адрес Ollama-сервера |
| `OLLAMA_MODEL` | `llama3` | Название модели в Ollama |

> `host.docker.internal` — стандартный DNS-адрес хоста из Docker-контейнера на Mac и Windows.  
> На Linux может потребоваться указать IP явно или добавить `extra_hosts` в `docker-compose.yml` (см. ниже).

---

## Структура проекта

```
vktovmajor/
├── bot.py             # Точка входа, обработчики событий VK
├── ollama_client.py   # Клиент Ollama, история контекста по беседам
├── responses.py       # Запасные шаблоны ответов (если Ollama недоступна)
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── .env.example       # Шаблон конфига
└── .gitignore
```

---

## Устранение проблем

**Бот не отвечает через Ollama, но отвечает шаблонно**  
→ Ollama не запущена или недоступна. Проверить: `curl http://localhost:11434/api/tags`

**Ошибка `KeyError: 'VK_TOKEN'` / `'VK_GROUP_ID'`**  
→ Файл `.env` не создан или содержит пустые значения. Скопировать из `.env.example` и заполнить.

**На Linux бот не достучится до Ollama через `host.docker.internal`**  
→ Добавить в `docker-compose.yml` секцию `extra_hosts`:
```yaml
services:
  tovmajor:
    extra_hosts:
      - "host.docker.internal:host-gateway"
```

---

## Деплой (опционально)

Для постоянной работы можно запустить через **systemd**, **supervisor** или любой PaaS.

Пример systemd-юнита `/etc/systemd/system/tovmajor.service`:

```ini
[Unit]
Description=Товарищ Майор VK Bot
After=network.target docker.service

[Service]
WorkingDirectory=/opt/vktovmajor
ExecStart=docker compose up
ExecStop=docker compose down
Restart=always

[Install]
WantedBy=multi-user.target
```
