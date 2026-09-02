#!/usr/bin/env python3
"""Raise an existing X11 GUI window for passive visual inspection."""

import argparse
import ctypes
import ctypes.util


CLIENT_MESSAGE = 33
SUBSTRUCTURE_NOTIFY_MASK = 1 << 19
SUBSTRUCTURE_REDIRECT_MASK = 1 << 20


class ClientMessageData(ctypes.Union):
    _fields_ = [
        ('b', ctypes.c_char * 20),
        ('s', ctypes.c_short * 10),
        ('l', ctypes.c_long * 5),
    ]


class XClientMessageEvent(ctypes.Structure):
    _fields_ = [
        ('type', ctypes.c_int),
        ('serial', ctypes.c_ulong),
        ('send_event', ctypes.c_int),
        ('display', ctypes.c_void_p),
        ('window', ctypes.c_ulong),
        ('message_type', ctypes.c_ulong),
        ('format', ctypes.c_int),
        ('data', ClientMessageData),
    ]


class XEvent(ctypes.Union):
    _fields_ = [
        ('type', ctypes.c_int),
        ('xclient', XClientMessageEvent),
        ('pad', ctypes.c_long * 24),
    ]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('window_id', type=lambda value: int(value, 0))
    args = parser.parse_args()

    lib = ctypes.CDLL(ctypes.util.find_library('X11'))
    lib.XOpenDisplay.argtypes = [ctypes.c_char_p]
    lib.XOpenDisplay.restype = ctypes.c_void_p
    lib.XDefaultRootWindow.argtypes = [ctypes.c_void_p]
    lib.XDefaultRootWindow.restype = ctypes.c_ulong
    lib.XInternAtom.argtypes = [ctypes.c_void_p, ctypes.c_char_p, ctypes.c_int]
    lib.XInternAtom.restype = ctypes.c_ulong
    lib.XMapRaised.argtypes = [ctypes.c_void_p, ctypes.c_ulong]
    lib.XMapRaised.restype = ctypes.c_int
    lib.XSetInputFocus.argtypes = [
        ctypes.c_void_p,
        ctypes.c_ulong,
        ctypes.c_int,
        ctypes.c_ulong,
    ]
    lib.XSetInputFocus.restype = ctypes.c_int
    lib.XSendEvent.argtypes = [
        ctypes.c_void_p,
        ctypes.c_ulong,
        ctypes.c_int,
        ctypes.c_long,
        ctypes.POINTER(XEvent),
    ]
    lib.XSendEvent.restype = ctypes.c_int
    lib.XFlush.argtypes = [ctypes.c_void_p]
    lib.XFlush.restype = ctypes.c_int
    lib.XCloseDisplay.argtypes = [ctypes.c_void_p]
    lib.XCloseDisplay.restype = ctypes.c_int

    display = lib.XOpenDisplay(None)
    if not display:
        raise SystemExit('cannot open X display')
    root = lib.XDefaultRootWindow(display)
    active_atom = lib.XInternAtom(display, b'_NET_ACTIVE_WINDOW', False)

    lib.XMapRaised(display, args.window_id)
    event = XEvent()
    event.xclient.type = CLIENT_MESSAGE
    event.xclient.send_event = True
    event.xclient.display = display
    event.xclient.window = args.window_id
    event.xclient.message_type = active_atom
    event.xclient.format = 32
    event.xclient.data.l[0] = 2
    event.xclient.data.l[1] = 0
    lib.XSendEvent(
        display,
        root,
        False,
        SUBSTRUCTURE_REDIRECT_MASK | SUBSTRUCTURE_NOTIFY_MASK,
        ctypes.byref(event),
    )
    lib.XSetInputFocus(display, args.window_id, 2, 0)
    lib.XFlush(display)
    lib.XCloseDisplay(display)


if __name__ == '__main__':
    main()
