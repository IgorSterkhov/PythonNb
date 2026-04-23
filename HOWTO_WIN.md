# Как запустить Jupyter Lab на чистом Windows (без WSL)

Инструкция если ты работаешь из Windows напрямую, без WSL.
Для WSL2 — см. [HOWTO.md](HOWTO.md).

## Требования

- **Python 3.12** — скачай с https://www.python.org/downloads/
  - при установке поставь галку **"Add Python to PATH"**
- **KeePassXC** с базой `.kdbx`, в которой есть группа `ClickHouse`
- **CA-сертификат** для SSL подключения к ClickHouse (`ca.pem` или `.crt`)
- (опционально) **VS Code** с расширениями Python и Jupyter — если хочешь
  работать с ноутбуками прямо в нём

## Структура записей в KeePassXC

В группе `ClickHouse` каждая запись — один сервер:

| Поле     | Назначение                                    |
|----------|-----------------------------------------------|
| Title    | Имя/алиас сервера (напр. `prod-main`)         |
| URL      | `host:port` (напр. `ch01.example.com:8443`)   |
| Username | Логин                                         |
| Password | Пароль                                        |

## Первичная настройка (один раз)

Открой `cmd` или `PowerShell` в папке проекта:

```cmd
cd C:\PythonNb
```

### 1. Создать виртуальное окружение

```cmd
py -3.12 -m venv .venv
```

Проверь версию:

```cmd
.venv\Scripts\python --version
```

Должно быть `Python 3.12.x`.

### 2. Установить зависимости

```cmd
.venv\Scripts\python -m pip install --upgrade pip
.venv\Scripts\pip install jupyterlab ipykernel clickhouse-connect pykeepass pandas matplotlib
```

### 3. Зарегистрировать kernel

```cmd
.venv\Scripts\python -m ipykernel install --user --name=PythonNb --display-name="PythonNb (3.12)"
```

После этого kernel `PythonNb (3.12)` будет доступен и в Jupyter Lab, и в VS Code.

### 4. Создать `run.bat`

```cmd
copy run.bat.example run.bat
```

Открой `run.bat` в редакторе и поправь пути:

```bat
set "KEEPASS_DB_PATH=C:\Users\YourName\Documents\KeePass\database.kdbx"
set "CH_CA_CERT_PATH=C:\Users\YourName\certs\ca.pem"
```

`run.bat` добавлен в `.gitignore` — пути не попадут в репозиторий.

## Ежедневный запуск

Двойным кликом по `run.bat` — или из консоли:

```cmd
run.bat
```

Откроется браузер с Jupyter Lab.

## Ручной запуск (без скрипта)

```cmd
cd C:\PythonNb
.venv\Scripts\activate
set "KEEPASS_DB_PATH=C:\path\to\database.kdbx"
set "CH_CA_CERT_PATH=C:\path\to\ca.pem"
jupyter lab
```

В PowerShell синтаксис переменных другой:

```powershell
cd C:\PythonNb
.\.venv\Scripts\Activate.ps1
$env:KEEPASS_DB_PATH = "C:\path\to\database.kdbx"
$env:CH_CA_CERT_PATH = "C:\path\to\ca.pem"
jupyter lab
```

Если PowerShell ругается на выполнение `Activate.ps1`, один раз разреши скрипты
для текущего пользователя:

```powershell
Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned
```

## Использование в ноутбуке

Так же, как в WSL-инструкции:

```python
from ch_secrets import get_clients

clients = get_clients(group="ClickHouse")

for name, client in clients.items():
    result = client.query("SELECT count() FROM system.tables")
    print(f"{name}: {result.result_rows}")
```

При первом вызове попросит мастер-пароль KeePassXC.

## Запуск через VS Code

1. Открыть папку `PythonNb` в VS Code (`File → Open Folder...`)
2. Открыть любой `.ipynb`
3. В правом верхнем углу выбрать kernel `PythonNb (3.12)`
4. Чтобы переменные окружения были видны ноутбуку — либо задай их в системе
   (`System Properties → Environment Variables`), либо запусти VS Code из
   `cmd`/`PowerShell`, где они уже выставлены

## Частые проблемы

- **`'py' не является внутренней или внешней командой`** — Python не добавлен в PATH.
  Переустанови Python с галкой "Add Python to PATH" или вызывай полным путём:
  `C:\Users\YourName\AppData\Local\Programs\Python\Python312\python.exe`.
- **`ipykernel not found`** в Jupyter — забыли шаг «Зарегистрировать kernel».
- **SSL-ошибки при подключении к ClickHouse** — проверь, что `CH_CA_CERT_PATH`
  указывает на валидный `.pem` и что у файла есть права на чтение.
- **Кириллица в путях** — иногда вызывает проблемы. Лучше держать `.kdbx` и
  проект в папках без русских букв.
