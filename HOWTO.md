# Как запустить Jupyter Lab (WSL2)

Инструкция для установленной системы в WSL2. Для чистого Windows без WSL —
см. [HOWTO_WIN.md](HOWTO_WIN.md).

## Требования

- Python 3.12 (установлен в WSL2)
- KeePassXC с базой `.kdbx`, в которой есть группа `ClickHouse`
- CA-сертификат для SSL подключения к ClickHouse

## Структура записей в KeePassXC

В группе `ClickHouse` каждая запись — один сервер:

| Поле     | Назначение                                    |
|----------|-----------------------------------------------|
| Title    | Имя/алиас сервера (напр. `prod-main`)         |
| URL      | `host:port` (напр. `ch01.example.com:8443`)   |
| Username | Логин                                         |
| Password | Пароль                                        |

## Быстрый запуск (рекомендуется)

Один раз настрой скрипт:

```bash
cd ~/Dev/PythonNb
cp run.sh.example run.sh
chmod +x run.sh
# открой run.sh и впиши свои пути KEEPASS_DB_PATH и CH_CA_CERT_PATH
```

Дальше каждый раз для запуска:

```bash
./run.sh
```

Скрипт сам активирует venv, выставит переменные окружения и поднимет Jupyter Lab.

`run.sh` добавлен в `.gitignore` — твои пути не попадут в репозиторий.

## Ручной запуск (без скрипта)

1. Активировать виртуальное окружение:

```bash
cd ~/Dev/PythonNb
source .venv/bin/activate
```

2. (Опционально) Задать переменные окружения, чтобы не указывать пути каждый раз:

```bash
export KEEPASS_DB_PATH="/path/to/your/database.kdbx"
export CH_CA_CERT_PATH="/path/to/ca.pem"
```

3. Запустить Jupyter Lab:

```bash
jupyter lab
```

Откроется браузер с интерфейсом Jupyter Lab.

## Использование в ноутбуке

```python
from ch_secrets import get_clients

# Если env-переменные заданы (в т.ч. через run.sh):
clients = get_clients(group="ClickHouse")

# Или с явными путями:
clients = get_clients(
    kdbx_path="/path/to/your/database.kdbx",
    group="ClickHouse",
    ca_cert="/path/to/ca.pem"
)
```

При вызове будет запрошен мастер-пароль KeePassXC (один раз за сессию).

```python
# Запрос на всех серверах
for name, client in clients.items():
    result = client.query("SELECT count() FROM system.tables")
    print(f"{name}: {result.result_rows}")

# Работа с конкретным сервером
client = clients["prod-main"]
result = client.query("SHOW DATABASES")
```

## Запуск через VS Code

1. Открыть `.ipynb` файл в VS Code
2. В правом верхнем углу выбрать kernel `PythonNb (3.12)`
3. Работать как обычно
