import board, digitalio, time, usb_hid
import adafruit_ssd1306
from adafruit_hid.keyboard import Keyboard
from adafruit_hid.keycode import Keycode
from adafruit_hid.consumer_control import ConsumerControl
from adafruit_hid.consumer_control_code import ConsumerControlCode

kbd = Keyboard(usb_hid.devices)
cc = ConsumerControl(usb_hid.devices)

i2c = board.I2C()
o = adafruit_ssd1306.SSD1306_I2C(128, 32, i2c)
o.fill(0); o.show()

v = 50

def upd():
    o.fill(0)
    o.text("VOL {}".format(v), 0, 0, 1)
    o.show()

btns = [digitalio.DigitalInOut(p) for p in (board.GP26, board.GP27, board.GP28, board.GP2)]
for b in btns:
    b.direction = digitalio.Direction.INPUT
    b.pull = digitalio.Pull.UP

st = [1] * 4
mac = [
    [Keycode.GUI, Keycode.ONE],
    [Keycode.GUI, Keycode.TWO],
    [Keycode.CONTROL, Keycode.SHIFT, Keycode.ESCAPE],
    [Keycode.GUI, Keycode.R],
]

ea = digitalio.DigitalInOut(board.GP0)
eb = digitalio.DigitalInOut(board.GP1)
for e in (ea, eb):
    e.direction = digitalio.Direction.INPUT
    e.pull = digitalio.Pull.UP

la, lb = ea.value, eb.value
upd()

while 1:
    for i, b in enumerate(btns):
        pr = not b.value
        if pr and st[i]:
            kbd.press(*mac[i])
            kbd.release_all()
        st[i] = pr

    a, bv = ea.value, eb.value
    if a != la and not a:
        if bv:
            v = min(100, v + 5)
            cc.send(ConsumerControlCode.VOLUME_INCREMENT)
        else:
            v = max(0, v - 5)
            cc.send(ConsumerControlCode.VOLUME_DECREMENT)
        upd()
    if a != la or bv != lb:
        la, lb = a, bv

    time.sleep(0.01)
