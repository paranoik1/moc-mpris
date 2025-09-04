#!/usr/bin/env python3
import subprocess
from traceback import print_exc

import dbus
import dbus.service
from dbus.mainloop.glib import DBusGMainLoop
from gi.repository import GLib


DBusGMainLoop(set_as_default=True)

BUS_NAME = "org.mpris.MediaPlayer2.moc"
OBJECT_PATH = "/org/mpris/MediaPlayer2"

# Состояния воспроизведения
PLAYBACK_STATUS = {"STOP": "Stopped", "PLAY": "Playing", "PAUSE": "Paused"}


def run_moc_command(*args):
    cmd = ["mocp"] + list(args)
    try:
        result = subprocess.run(cmd)
        return result.returncode == 0
    except Exception:
        print_exc()
        return False


def get_moc_status():
    try:
        result = subprocess.check_output(["mocp", "-i"], text=True)
    except Exception:
        print_exc()
        return None

    status = {}
    for line in result.strip().splitlines():
        if ":" in line:
            key, value = line.split(":", 1)
            status[key.strip()] = value.strip()

    return status


class MocMPRIS(dbus.service.Object):
    def __init__(self):
        bus = dbus.SessionBus()
        bus.request_name(BUS_NAME)
        bus_name = dbus.service.BusName(BUS_NAME, bus=bus)
        super().__init__(bus, OBJECT_PATH, bus_name)

    # --- org.mpris.MediaPlayer2 (корневой интерфейс) ---

    @dbus.service.method(
        dbus_interface="org.mpris.MediaPlayer2", in_signature="", out_signature=""
    )
    def Quit(self):
        run_moc_command("-x")

    @dbus.service.method(
        dbus_interface="org.freedesktop.DBus.Properties",
        in_signature="ss",
        out_signature="v",
    )
    def Get(self, interface_name, property_name):
        return self.GetAll(interface_name)[property_name]

    @dbus.service.method(
        dbus_interface="org.freedesktop.DBus.Properties",
        in_signature="s",
        out_signature="a{sv}",
    )
    def GetAll(self, interface_name):
        if interface_name == "org.mpris.MediaPlayer2":
            return {
                "CanQuit": False,
                "Fullscreen": False,
                "CanSetFullscreen": False,
                "CanRaise": False,
                "HasTrackList": False,
                "Identity": "MOC Player",
                "SupportedUriSchemes": dbus.Array([dbus.String("file")], signature="s"),
                "SupportedMimeTypes": dbus.Array([], signature="s"),
            }
        elif interface_name == "org.mpris.MediaPlayer2.Player":
            status = get_moc_status()

            playback = "Stopped"
            if status:
                state = status.get("State")
                playback = PLAYBACK_STATUS[state]

            return {
                "PlaybackStatus": dbus.String(playback),
                "LoopStatus": dbus.String("None"),
                "Rate": dbus.Double(1.0),
                "Shuffle": dbus.Boolean(False),
                "Volume": dbus.Double(1.0),
                "Position": dbus.Int64(0),
                "MinimumRate": dbus.Double(1.0),
                "MaximumRate": dbus.Double(1.0),
                "CanGoNext": dbus.Boolean(True),
                "CanGoPrevious": dbus.Boolean(True),
                "CanPlay": dbus.Boolean(True),
                "CanPause": dbus.Boolean(True),
                "CanSeek": dbus.Boolean(False),
                "CanControl": dbus.Boolean(True),
            }
        else:
            raise dbus.exceptions.DBusException(
                "org.freedesktop.DBus.Properties.UnknownInterface",
                f"Interface {interface_name} не поддерживается",
            )

    # --- org.mpris.MediaPlayer2.Player ---
    # @dbus.service.method(dbus_interface="org.mpris.MediaPlayer2.Player")
    # def Seek(self, seek: int):
    #     run_moc_command("-k", str(seek / 1000))

    @dbus.service.method(dbus_interface="org.mpris.MediaPlayer2.Player")
    def PlayPause(self):
        run_moc_command("-G")

    @dbus.service.method(dbus_interface="org.mpris.MediaPlayer2.Player")
    def Play(self):
        run_moc_command("-U")

    @dbus.service.method(dbus_interface="org.mpris.MediaPlayer2.Player")
    def Pause(self):
        run_moc_command("-P")

    @dbus.service.method(dbus_interface="org.mpris.MediaPlayer2.Player")
    def Stop(self):
        run_moc_command("-s")

    @dbus.service.method(dbus_interface="org.mpris.MediaPlayer2.Player")
    def Next(self):
        run_moc_command("-f")

    @dbus.service.method(dbus_interface="org.mpris.MediaPlayer2.Player")
    def Previous(self):
        run_moc_command("-r")


if __name__ == "__main__":
    process = subprocess.run(["mocp", "-S"], capture_output=True, text=True)
    if process.returncode != 0:
        if "Server is already running" in process.stdout.strip():
            raise RuntimeError("MOC Server не удалось запустить")

    player = MocMPRIS()
    print("MPRIS-сервис для MOC запущен.")
    loop = GLib.MainLoop()
    loop.run()
