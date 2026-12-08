"""
XIAO Media Macropad - CircuitPython
Buttons : GP26, GP27, GP28, GP2
Encoder : GP0 (A), GP1 (B)
OLED    : GP6 (SDA), GP7 (SCL), SSD1306 I2C
"""

import board, digitalio, time, displayio, terminalio
import usb_hid
from adafruit_display_text import label
import adafruit_ssd1306
from adafruit_hid.keyboard import Keyboard
from adafruit_hid.keycode import Keycode
from adafruit_hid.consumer_control import ConsumerControl
from adafruit_hid.consumer_control_code import ConsumerControlCode

# --- HID ---
kbd = Keyboard(usb_hid.devices)
cc  = ConsumerControl(usb_hid.devices)

# --- OLED ---
i2c = board.I2C()
disp = adafruit_ssd1306.SSD1306_I2C(128, 32, i2c, addr=0x3C)
disp.fill(0); disp.show()

vol_lbl = label.Label(terminalio.FONT, text="VOL: 50%", color=0xFFFFFF, x=4, y=18)
msg_lbl = label.Label(terminalio.FONT, text="", color=0xFFFFFF, x=40, y=28)

grp = displayio.Group()
grp.append(vol_lbl)
grp.append(msg_lbl)
disp.show(grp)

volume = 50
last_vol = 50
bar = displayio.Bitmap(100, 10, 1)
pal = displayio.Palette(1); pal[0] = 0xFFFFFF
tile = displayio.TileGrid(bar, pixel_shader=pal, x=12, y=4)
grp.append(tile)

def redraw():
    vol_lbl.text = f"VOL: {volume}%"
    for y in range(10):
        for x in range(100):
            bar[x, y] = 1 if x < volume else 0
    disp.show(grp)

def anim(text, sec=0.15):
    msg_lbl.text = text
    disp.show(grp)
    time.sleep(sec)
    msg_lbl.text = ""
    disp.show(grp)

# --- Buttons ---
btn_pins = [board.GP26, board.GP27, board.GP28, board.GP2]
btns = []
for p in btn_pins:
    io = digitalio.DigitalInOut(p)
    io.direction = digitalio.Direction.INPUT
    io.pull = digitalio.Pull.UP
    btns.append(io)

MACROS = [
    [Keycode.GUI, Keycode.ONE],            # Win + 1
    [Keycode.GUI, Keycode.TWO],            # Win + 2
    [Keycode.CONTROL, Keycode.SHIFT, Keycode.ESCAPE],  # Task Manager
    [Keycode.GUI, Keycode.R],              # Run dialog
]
last_btn = [True] * 4

# --- Encoder ---
ea = digitalio.DigitalInOut(board.GP0); eb = digitalio.DigitalInOut(board.GP1)
for e in (ea, eb):
    e.direction = digitalio.Direction.INPUT; e.pull = digitalio.Pull.UP
la, lb = ea.value, eb.value

redraw()

while True:
    # Buttons + ANIMATION: key flash
    for i, b in enumerate(btns):
        pr = not b.value
        if pr and last_btn[i]:
            kbd.press(*MACROS[i]); kbd.release_all()
            anim(f"KEY {i+1}")
        last_btn[i] = pr

    # Encoder + ANIMATION: volume up / down
    a, bv = ea.value, eb.value
    if a != la or bv != lb:
        if not a and la:
            if bv:
                volume = min(100, volume + 5)
                cc.send(ConsumerControlCode.VOLUME_INCREMENT)
                anim("▲ UP")
            else:
                volume = max(0, volume - 5)
                cc.send(ConsumerControlCode.VOLUME_DECREMENT)
                anim("▼ DOWN")
            redraw()
        la, lb = a, bv

    # ANIMATION: mute flash (only on transition to 0)
    if volume == 0 and last_vol != 0:
        anim("MUTE")
    last_vol = volume

    time.sleep(0.01)
