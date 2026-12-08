import sensor, image, time
from pyb import Pin, Timer
import pyb, math, tf, uos, gc

# =========================================================
# CAMERA
# =========================================================
sensor.reset()
sensor.set_pixformat(sensor.RGB565)
sensor.set_framesize(sensor.QVGA) # 320x240
#sensor.set_windowing(96, 96)
sensor.skip_frames(time=1500)

sensor.set_vflip(True)
sensor.set_hmirror(True)

sensor.set_auto_gain(True)
sensor.set_auto_whitebal(True)

clock = time.clock()

net = None
labels = None
min_confidence = 0.5



try:
    # load the model, alloc the model file on the heap if we have at least 64K free after loading
    net1 = tf.load("trained.tflite", load_to_fb=uos.stat('trained.tflite')[6] > (gc.mem_free() - (64*1024)))
except Exception as e:
    raise Exception('test (' + str(e) + ')')

try:
    labels = [line.rstrip('\n') for line in open("labels.txt")]
except Exception as e:
    raise Exception('Failed to load "labels.txt", did you copy the .tflite and labels.txt file onto the mass-storage device? (' + str(e) + ')')

colors = [
    (0,   0,   255),
    (  255, 0,   0),
    (0, 255,   0),
    (  120,   255, 255),
    (255,   0, 255),
    (  0, 255, 255),
    (255, 255, 255),
]

ledr = pyb.LED(1)
ledg = pyb.LED(2)
ledb = pyb.LED(3)



while True:

    img = sensor.snapshot()

    for blob in img.find_blobs([(0, 30, 15, 50, 0, 50)], merge = True, invert = False,roi = (0, 50, 320, 190),pixels_threshold=1200):
        img.draw_rectangle(blob.rect(),color = (0,0,255),thickness = 2)
        img.draw_cross(blob.cx(),blob.cy(),(0,255,0),size=10)
        if blob.w()>blob.h()*4 and abs(blob.cx()-160)<5:
            ledr.on()
            pyb.delay(100)
    for blob in img.find_blobs([(20, 55, -50, -10, 15, 50)], merge = True, invert = False,roi = (0, 50, 320, 190),pixels_threshold=1200):
        img.draw_rectangle(blob.rect(),color = (255,0,0),thickness = 2)
        img.draw_cross(blob.cx(),blob.cy(),(0,0,255),size=10)
        if blob.w()>blob.h()*4 and abs(blob.cx()-160)<5:
            ledg.on()
            pyb.delay(100)
    ledr.off()
    ledg.off()

    balls = net1.detect(img.crop(roi=[70,60,180,180]), thresholds=[(math.ceil(0.6 * 255), 255)])
    #img.draw_rectangle(53,0,134,134, colour=(255, 0, 0), thickness=2)
    if len(balls[1])>0:
        for ball in balls[1]:
            [x,y,w,h] = ball.rect()
            cx = math.floor(x+(w/2))
            cy = math.floor(y+(h/2))
            img.draw_circle((cx, cy, 15), color=(0,0,0))
            if 0<cy<110:
                ledr.off()
                ledg.on()
                ledb.off()
                print('s')
                val = 'a'
                pyb.delay(1000)
    else:
       ledr.on()
       ledg.on()
       ledb.on()


