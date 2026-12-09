
import cv2
import os
import time
import argparse

parser = argparse.ArgumentParser()

parser.add_argument("--name", default="test")
parser.add_argument("--count", type=int, default=5)
parser.add_argument("--interval", type=float, default=7)
parser.add_argument("--sharp-min", type=float, default=60)

args = parser.parse_args()

out = os.path.expanduser("~/dataset/" + args.name)
os.makedirs(out, exist_ok=True)

cap = cv2.VideoCapture(0)
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

if not cap.isOpened():
    print("Camera not detected!")
    exit()

count = sum(name.lower().endswith(".jpg") for name in os.listdir(out))
last = 0

print("Camera started!")
print("SPACE = Capture")
print("A = Auto capture ON/OFF")
print("Q = Quit")

auto = False

while True:

    ret, frame = cap.read()

    if not ret:
        break

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    sharpness = cv2.Laplacian(gray, cv2.CV_64F).var()

    display = frame.copy()

    cv2.putText(display, f"Sharpness: {sharpness:.1f}",
                (10, 30), cv2.FONT_HERSHEY_SIMPLEX,
                0.7, (0, 255, 0), 2)

    cv2.putText(display, f"Photos: {count}",
                (10, 60), cv2.FONT_HERSHEY_SIMPLEX,
                0.7, (0, 255, 0), 2)

    cv2.imshow("PDE3802 Camera Preview", display)

    key = cv2.waitKey(1) & 0xFF

    capture = False

    if key == ord('q'):
        break

    if key == ord('a'):
        auto = not auto
        print("Auto capture:", auto)

    if key == 32:
        capture = True

    if auto and time.time() - last >= args.interval:
        capture = True

    if capture:
        last = time.time()

        if sharpness >= args.sharp_min:
            filename = os.path.join(
                out, f"{args.name}_{time.time_ns()}.jpg"
            )

            cv2.imwrite(filename, frame)
            count += 1

            print(f"Saved {filename}")
        else:
            print("Image too blurry. Retrying...")

cap.release()
cv2.destroyAllWindows()

print(f"Finished! {count} photos saved.")

