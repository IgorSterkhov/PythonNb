# PythonNb

Рабочая среда Jupyter Lab для аналитики на нескольких инстансах ClickHouse.

## Назначение

Папка-песочница для ad-hoc исследований и регулярных проверок, которые надо выполнять
сразу на многих рабочих ClickHouse серверах (например: «посчитай эту метрику на всех
прод-кластерах», «сравни схему таблицы», «проверь данные после релиза»).

## Ключевые идеи

- **Один venv на проект.** Зависимости изолированы, не конфликтуют с глобальными.
- **Секреты не в коде и не в файлах проекта.** Логины/пароли от ClickHouse хранятся
  в существующей базе KeePassXC пользователя и читаются оттуда при старте ноутбука.
  В репозитории нет `.env`, никаких `secrets.yaml` и т.п.
- **Единая точка входа для подключений.** Модуль `ch_secrets.py` возвращает dict
  `{имя_сервера: clickhouse_connect.Client}` — удобно для циклов по всем серверам.
- **SSL с общим CA.** Все подключения — `secure=True`, путь к CA-сертификату задаётся
  один раз (аргументом или через env).

## Структура

```
PythonNb/
├── .venv/              — виртуальное окружение Python 3.12
├── ch_secrets.py                 — модуль чтения секретов из KeePassXC + фабрика клиентов
├── example.ipynb                      — минимальный пример подключения
├── examples_data_engineer.ipynb       — шаблон: product_id → выборка с нескольких серверов + графики
├── examples_data_engineer_demo.ipynb  — демо того же шаблона с фейковыми данными и выполненными output'ами (для превью на GitHub)
├── run.sh.example                — шаблон запуска в WSL (скопировать в run.sh)
├── run.bat.example               — шаблон запуска в чистом Windows (скопировать в run.bat)
├── HOWTO.md                      — инструкция по запуску (WSL2)
├── HOWTO_WIN.md                  — инструкция по запуску (чистый Windows)
├── README.md           — этот файл
├── CLAUDE.md           — контекст для LLM-ассистентов
└── .gitignore
```

## Установленные пакеты

- `jupyterlab` — основной интерфейс
- `ipykernel` — ядро, зарегистрировано как `PythonNb (3.12)`, видно из Jupyter Lab и VS Code
- `clickhouse-connect` — клиент ClickHouse (поверх HTTP/HTTPS)
- `pykeepass` — чтение `.kdbx` напрямую из Python
- `pandas`, `matplotlib` — таблицы и графики в ноутбуках

## Как работать с секретами

В KeePassXC должна быть группа (по умолчанию `ClickHouse`), в ней по одной записи
на сервер:

| Поле     | Что хранит                                      |
|----------|-------------------------------------------------|
| Title    | Алиас сервера (используется как ключ в dict)    |
| URL      | `host:port` (например `ch01.example.com:8443`)  |
| Username | Логин                                           |
| Password | Пароль                                          |

Мастер-пароль запрашивается через `getpass()` один раз за сессию — не сохраняется
в коде, не логируется.

## Запуск

- **WSL2** — см. [HOWTO.md](HOWTO.md), запуск через `./run.sh`
- **Чистый Windows** — см. [HOWTO_WIN.md](HOWTO_WIN.md), запуск через `run.bat`

Скрипты `run.sh` / `run.bat` создаются копированием из `*.example` и локально
правятся под свои пути (в `.gitignore`, в репозиторий не попадают).

## Посмотреть как это работает (без установки)

- [`examples_data_engineer_demo.ipynb`](examples_data_engineer_demo.ipynb) — демо
  с фейковыми данными и заранее выполненными ячейками. GitHub рендерит ноутбук
  вместе с таблицами и графиками — открой файл в GitHub, чтобы увидеть результат
  прямо в браузере, без клонирования и установки.
- [`examples_data_engineer.ipynb`](examples_data_engineer.ipynb) — рабочий шаблон
  для реальных запросов (тот же по структуре, но ходит в настоящий ClickHouse
  через `ch_secrets`).
- [`example.ipynb`](example.ipynb) — минимальный пример подключения.

## Использование в ноутбуке

```python
from ch_secrets import get_clients

clients = get_clients(group="ClickHouse")

for name, client in clients.items():
    res = client.query("SELECT count() FROM system.tables")
    print(name, res.result_rows)
```
