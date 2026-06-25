# systemd-udevd High CPU Diagnostics

> Как определить и устранить аномальную нагрузку CPU от systemd-udevd.

## Симптомы

- `ps aux --sort=-%cpu | head -10` показывает несколько `systemd-udevd` процессов с 3-12% CPU каждый
- Суммарная нагрузка от udevd может достигать 30-50% CPU
- Load average высокий (10-40+), но dockerd и Hermes объясняют только часть
- Время работы системы (uptime) — дни/недели, udevd процессы работают стабильно

## Причина

systemd-udevd обрабатывает события устройств (uevents) от ядра. Каждое событие — изменение состояния аппаратного устройства (подключение/отключение USB, изменение блочного устройства, DRM-события, сетевое подключение).

Ненормально высокая CPU означает **циклический поток uevents** — ядро генерирует события, udevd обрабатывает их, но что-то в ответ вызывает новое событие, и так по кругу.

Распространённые причины:
1. **Проблемный блочное устройство / диск** — частые изменения состояния диска (SATA link reset, реконнект)
2. **USB-устройство в цикле** — подключение → обнаружение → сброс → отключение → подключение
3. **DRM/графика** — переключение режимов, горячее подключение HDMI
4. **Сетевой интерфейс** — flapping (частые up/down)
5. **Старый/сломанный udev rule** — правило, которое само вызывает новое событие

## Диагностика на хосте

### Шаг 1: Udevadm monitor (поток событий)

```bash
udevadm monitor --property --kernel --subsystem-match=block
```

Замени `block` на `drm`, `usb`, `net` и т.д. Если увидишь повторяющиеся события с интервалом < 1 секунды — найден проблемный subsystem.

Без фильтра (много шума):
```bash
udevadm monitor
```

### Шаг 2: Логи udevd

```bash
journalctl -u systemd-udevd --since '10 min ago' --no-pager | tail -50
```

Ищи повторяющиеся ошибки от одного и того же device path.

### Шаг 3: Dmesg — события ядра

```bash
dmesg | tail -30
```

Ищи сообщения о:
- `reset high-speed USB device`
- `link not ready`
- `device offline`
- `buffer I/O error`
- `DRM: ... hotplug`

### Шаг 4: Какой subsystem шумит

```bash
# Статистика по subsys (требуется udevadm)
for s in block usb drm net pci; do
  echo "=== $s ==="
  udevadm monitor --subsystem-match=$s --property 2>/dev/null &
  PID=$!
  sleep 2
  kill $PID 2>/dev/null
done
```

## Исправление

### Быстрое (reset)

```bash
systemctl restart systemd-udevd
```

Сброс демона может разорвать цикл. Если причина в мимолётном сбое — этого достаточно.

### Постоянное

Если проблема возвращается — найти виновника:

```bash
# 1. Найти pid udevd процессов
ps aux | grep systemd-udevd

# 2. strace одного (осторожно — нагрузка!)
strace -p <PID> -e trace=read,recvmsg -c -S time 2>&1 &
sleep 10
kill %1

# 3. Определить subsystem из strace (ищи uevent строки)
```

Если виновник — конкретное устройство:
- Для блочных устройств: проверить SMART (`smartctl -a /dev/sdX`), заменить диск
- Для USB: `lsusb -v`, отключить/обновить прошивку устройства
- Для DRM: проверить `xrandr --query`, отключить DPMS
- Если устройство не нужно — отключить через BIOS
- Если модуль ядра не нужен — blacklist: `echo "blacklist <module>" > /etc/modprobe.d/blacklist-<name>.conf && update-initramfs -u`

## Когда не паниковать

systemd-udevd имеет встроенный rate-limit (по умолч. 10k events / 2s). При устойчивом потоке udevd может показывать 3-5% CPU — это нормально при загрузке/выгрузке модулей. Беспокоиться стоит, если:
- нагрузка держится **часами** без изменений
- несколько процессов udevd стабильно > 5% CPU каждый
- load average > 10 при низком user CPU
