"""
Модуль для безопасного чтения секретов ClickHouse из KeePassXC (.kdbx)
и создания подключений clickhouse_connect.
"""

import os
from getpass import getpass
from urllib.parse import urlparse

from pykeepass import PyKeePass
import clickhouse_connect


def load_entries(kdbx_path=None, password=None, keyfile=None, group="ClickHouse"):
    """
    Читает записи из указанной группы KeePassXC базы.

    Параметры:
        kdbx_path: путь к .kdbx файлу (или env KEEPASS_DB_PATH)
        password: мастер-пароль (если None — запросит через getpass)
        keyfile: путь к key-file (опционально)
        group: имя группы в KeePassXC

    Возвращает:
        dict {title: {host, port, username, password}}
    """
    kdbx_path = kdbx_path or os.environ.get("KEEPASS_DB_PATH")
    if not kdbx_path:
        raise ValueError(
            "Укажи путь к .kdbx: аргументом kdbx_path или через env KEEPASS_DB_PATH"
        )

    if password is None:
        password = getpass("Мастер-пароль KeePassXC: ")

    kp = PyKeePass(kdbx_path, password=password, keyfile=keyfile)

    kp_group = kp.find_groups(name=group, first=True)
    if kp_group is None:
        raise ValueError(f"Группа '{group}' не найдена в базе KeePassXC")

    entries = {}
    for entry in kp_group.entries:
        host = "localhost"
        port = 8443

        if entry.url:
            parsed = urlparse(entry.url if "://" in entry.url else f"https://{entry.url}")
            host = parsed.hostname or host
            port = parsed.port or port

        entries[entry.title] = {
            "host": host,
            "port": port,
            "username": entry.username or "default",
            "password": entry.password or "",
        }

    return entries


def get_clients(kdbx_path=None, password=None, keyfile=None,
                group="ClickHouse", ca_cert=None):
    """
    Возвращает dict {name: clickhouse_connect.Client} для всех серверов из группы.

    Параметры:
        kdbx_path: путь к .kdbx файлу (или env KEEPASS_DB_PATH)
        password: мастер-пароль (если None — запросит через getpass)
        keyfile: путь к key-file (опционально)
        group: имя группы в KeePassXC
        ca_cert: путь к CA-сертификату для SSL (или env CH_CA_CERT_PATH)

    Возвращает:
        dict {name: clickhouse_connect.driver.Client}
    """
    ca_cert = ca_cert or os.environ.get("CH_CA_CERT_PATH")

    entries = load_entries(
        kdbx_path=kdbx_path,
        password=password,
        keyfile=keyfile,
        group=group,
    )

    clients = {}
    for name, creds in entries.items():
        connect_kwargs = {
            "host": creds["host"],
            "port": creds["port"],
            "username": creds["username"],
            "password": creds["password"],
            "secure": True,
        }
        if ca_cert:
            connect_kwargs["ca_cert"] = ca_cert

        clients[name] = clickhouse_connect.get_client(**connect_kwargs)

    return clients
