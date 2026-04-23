"""
Data logger for
   8 FSR sensors
   2 ultrasonic sensors (distance in cm)

The Arduino sketch must send ONE line that contains all ten numbers, e.g.
  FSR:123,98,54,0,0,75,812,34	US1:17.6cm	US2:18.2cm
(The script simply pulls every number it can find out of the line.)

Keys while running
  u  upright          s  slouching
  l  lean-left        r  lean-right
  f  forward          b  backward
  o  off-chair
"""
import serial, csv, time, re, sys
from pynput import keyboard

# ------------ USER CONFIG ------------------------------------------------
PORT        = 'COM6'     # ← change for your system
BAUD        = 9600
DURATION_S  = 100000     # recording time, seconds
DEFAULT_LAB = 'unknown'
# -------------------------------------------------------------------------

current_label = DEFAULT_LAB
label_map = {
    'u':'upright', 's':'slouching',
    'l':'leaning_left', 'r':'leaning_right',
    'f':'forward', 'b':'backward',
    'o':'off_chair'
}

number_re = re.compile(r'-?\d+(?:\.\d+)?')   # matches int or float with optional -

def on_press(key):
    global current_label
    try:
        ch = key.char.lower()
        if ch in label_map:
            current_label = label_map[ch]
            print(f"[LABEL] {ch} → {current_label}")
    except AttributeError:
        pass

def start_keyboard_listener():
    listener = keyboard.Listener(on_press=on_press)
    listener.start()
    return listener

def main():

    csv_name = input("CSV file name: ").strip()
    if not csv_name.endswith('.csv'):
        csv_name += '.csv'

    listener = start_keyboard_listener()

    header = ['fsr1','fsr2','fsr3','fsr4','fsr5','fsr6','fsr7','fsr8',
              'us1_cm','us2_cm','timestamp','label']

    print("Press a key to label: u=Upright, s=Slouching, l=Left, r=Right, "
          "f=Forward, b=Back, o=Off")
    print(f"Logging for {DURATION_S} s → {csv_name}\n")

    with serial.Serial(PORT, BAUD, timeout=1) as ser, \
         open(csv_name,'w', newline='') as fp:

        writer = csv.writer(fp)
        writer.writerow(header)
        t0 = time.time()

        try:
            while time.time() - t0 < DURATION_S:
                raw = ser.readline().decode(errors='ignore').strip()
                if not raw:
                    continue

                # pull every number out of the line (FSR int, US float)
                nums = [float(n) for n in number_re.findall(raw)]

                if len(nums) == 10:                 # 8 + 2 numbers expected
                    row = nums + [time.time(), current_label]
                    writer.writerow(row)

                    # -- optional feedback -------------
                    print(f"t={row[10]-t0:7.2f}s  label={current_label}  "
                          f"US1={row[8]:.1f}cm  US2={row[9]:.1f}cm")
                else:
                    print("Skipped line (expected 10 numbers):", raw)

        except KeyboardInterrupt:
            print("\nLogging stopped by user.")

    listener.stop()
    print("\nDone, data saved to", csv_name)

if __name__ == '__main__':
    main()
