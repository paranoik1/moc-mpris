# 🎵 moc-mpris — MPRIS D-Bus интерфейс для MOC

Этот скрипт добавляет **MPRIS поддержку** к [MOC (Music On Console)](https://github.com/daper/moc), позволяя управлять плеером через стандартные инструменты Linux:  
`playerctl`, панели (Polybar, Waybar), клавиатура, уведомления и т.д.

---

## ✅ Возможности

- Управление воспроизведением: play, pause, play-pause, next, previous
- Поддержка `playerctl` (включая `playerctl status`, `playerctl play-pause` и др.)
- Автозапуск через `systemd --user`
- Совместимость с MPRIS v2 (работает с большинством DE и виджетов)

---

## 📦 Установка

Просто запусти скрипт установки:

```bash
./install.sh
```

Он:
- Скопирует `moc-mpris.py` в `~/.local/bin/`
- Разместит сервис в `~/.config/systemd/user/`
- Включит и запустит службу


## 🔁 После обновления

Если ты внесёшь изменения в скрипт:

```bash
./install.sh        # обновит файлы
systemctl --user restart moc-mpris.service
```

---

## 🛠 Требования

- Python 3
- `dbus-python`, `pygobject` (GLib)
- `mocp` (MOC установлен и работает)
- `playerctl` (опционально, для тестирования)

Установи зависимости (пример для Debian/Ubuntu):

```bash
sudo apt install moc python3-dbus python3-gi
```

Для Arch Linux:

```bash
sudo pacman -S moc python-dbus python-gobject
```

---

## 🧪 Проверка работы

```bash
playerctl --list-all     # должен показать 'moc'
playerctl status         # статус MOC
playerctl play-pause     # пауза/воспроизведение
```

---

## 📁 Структура проекта

```
.
├── install.sh          # скрипт установки и активации
├── moc-mpris.py        # основной D-Bus сервис
├── moc-mpris.service   # systemd user-сервис
└── README.md
```

