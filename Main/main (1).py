import sensor, time, math, uos, gc, pyb
from pyb import UART
import tf


uart = UART(3, 115200)
sensor.reset()                         # Reset and initialize the sensor.
sensor.set_pixformat(sensor.RGB565)    # Set pixel format to RGB565 (or GRAYSCALE)
sensor.set_framesize(sensor.QVGA)      # Set frame size to QVGA (320x240)
sensor.set_windowing((240, 160 ))       # Set 240x240 window.
sensor.skip_frames(time=2000)# Let the camera adjust.
sensor.set_vflip(True)

roi = (0, 110, 240, 45)

net = None
labels = None


try:
    # load the model, alloc the model file on the heap if we have at least 64K free after loading
    net1 = tf.load("TrainedS.tflite", load_to_fb=uos.stat('TrainedS.tflite')[6] > (gc.mem_free() - (64*1024)))
    ##print(dir(net1))
    net2 = tf.load("trainedB.tflite", load_to_fb=uos.stat('trainedB.tflite')[6] > (gc.mem_free() - (64*1024)))
except Exception as e:
    raise Exception('test (' + str(e) + ')')

# try:
#     labels = [line.rstrip('\n') for line in open("labels.txt")]
# except Exception as e:
#     raise Exception('Failed to load "labels.txt", did you copy the .tflite and labels.txt file onto the mass-storage device? (' + str(e) + ')')

colors = [ # Add more colors if you are detecting more than 7 types of classes at once.
    (0,   0,   255),
    (  255, 0,   0),
    (0, 255,   0),
    (  120,   255, 255),
    (255,   0, 255),
    (  0, 255, 255),
    (255, 255, 255),
]

led_r = pyb.LED(1)
led_g = pyb.LED(2)
led_b = pyb.LED(3)

val = b'a'
clock = time.clock()


while uart.any():
    uart.read(1)



while(True):
    clock.tick()
    img = sensor.snapshot()
    #img.gamma(gamma = 1 , contrast = 1 , brightness = .05)
    # roi = (112, 22, 30, 44)
    # stats = img.get_statistics(roi=roi)
    # ##print(stats.l_mean(), stats.l_median(), stats.l_max(), stats.l_mode())
    # # ###print("test")
    # # ##print("hey")
    # if stats.l_mean() < 60 and stats.l_mean() >45:
    #     ##print("yo")
    while uart.any():

        if uart.any():

            val = uart.read(1)

           # #print("RECEIVED:", val)
    # detect() returns all objects found in the image (splitted out per class already)
    # we skip class index 0, as that is the background, and then draw circles of the center
    # of our objects
    if val==b'a':
        led_r.off()
        led_g.on()
        led_b.on()

    if val==b'f':          # Fast Silver
        led_r.off()
        led_g.off()
        led_b.off()
        led_b.on()

        #img=img.gamma_corr(gamma=0.9,brightness=0.05)
        balls = net1.detect(img.crop(roi=[10,0,134,134]), thresholds=[(math.ceil(0.675 * 255), 255)])
       # img.draw_rectangle(10,0,134,150, colour=(255, 0, 0), thickness=2)
        if len(balls[1])>0:
            led_r.off()
            led_g.off()
            led_b.off()
            led_g.on()
            for ball in balls[1]:
                [x,y,w,h] = ball.rect()
                cx = math.floor(x+(w/2))
                cy = math.floor(y+(h/2))
                img.draw_circle((cx, cy, 15), color=(0,0,0))
                if 0<cy<110:#green led
                    led_r.off()
                    led_g.off()
                    led_b.off()
                    led_g.on()
                    uart.write('s')
                    val = b'a'
        else:
           led_r.off()
           led_g.off()
           led_b.on()
    if val==b'e':         #Fast black

        #img=img.gamma_corr(gamma=0.9,brightness=0.15)
        balls = net2.detect(img.crop(roi=[53,10,134,134]), thresholds=[(math.ceil(0.5 * 255), 255)])
        #img.draw_rectangle(53,10,134,134, color=(255, 0, 0), thickness=2)
        if len(balls[1])>0:
            for ball in balls[1]:
                [x,y,w,h] = ball.rect()
                cx = math.floor(x+(w/2))
                cy = math.floor(y+(h/2))
                if  0<cy<110:
                    img.draw_circle((cx, cy, 12), color=(0,255,0))
                    led_r.on()
                    led_g.off()
                    led_b.off()
                    uart.write('s')
                    val = b'a'
        else:
            led_r.off()
            led_g.off()
            led_b.on()
    if val==b'g':             # Green Wall
        #img = img.gamma_corr(gamma=1.15,contrast=1.4,brightness=0)
        for blob in img.find_blobs([(10, 30, -40, -10, 10, 40)],pixels_threshold=2000,merge=True,invert=False, area_threshold=900):
            if (blob.w()>blob.h()*3 or blob.w()>220) and 10<blob.cy()<195 and 90<blob.cx()<150:
                img.draw_rectangle(blob.rect(),color=(0,0,0),thickness=3)
                img.draw_cross(blob.cx(),blob.cy())
                ##print(blob.w(),blob.h())
                led_r.off()
                led_g.on()
                led_b.off()
                #print("GREEN SEEN!!")
                uart.write('s')
                val=b'a'
            else:
                led_r.off()
                led_g.off()
                led_b.on()
    if val==b'b':          # Double check for black
        #img = img.gamma_corr(gamma=1.2,contrast=1.5,brightness=0)
        ball_roi1 = [110,110,25,35]
        img.draw_rectangle(ball_roi1,color=(255,0,0),thickness=3)
        for blob in img.find_blobs([(10,60,-38,5,-10,50)],pixels_threshold=100,merge=True,invert=False,roi=ball_roi1):
            if (blob.w()>10):
                img.draw_cross(blob.cx(),blob.cy(),size=10,color=(255, 0, 0))
                ##print(blob.w(),blob.h())
                led_r.on()
                led_g.off()
                led_b.off()
                uart.write('s')
                val=b'a'
            else:
                led_r.off()
                led_g.off()
                led_b.on()
    if val==b'w':          # double check silver
        #img = img.gamma_corr(gamma=1.2,contrast=1.5,brightness=0)
        ball_roi1 = [93,15,10,10]
        #ball_roi1 = [98,28,10,14]
        img.draw_rectangle(ball_roi1,color=(255,0,0),thickness=2)
        for blob in img.find_blobs([(40,100,-15, 15,-15,15)],pixels_threshold=25,merge=True,invert=False,roi=ball_roi1):
            if (1):
                img.draw_cross(blob.cx(),blob.cy(),size=10,color=(0,0,255))
                ##print(blob.w(),blob.h())
                led_r.on()
                led_g.off()
                led_b.off()
                uart.write('s')
                val=b'a'
            else:
                led_r.off()
                led_g.off()
                led_b.on()
    if val==b'z':       # Does nothing. Not important
        roi = (108, 14, 36, 50)
        stats = img.get_statistics(roi=roi)
        ##print(stats.l_mean())
        if stats.l_mean() <35:
            led_r.off()
            led_g.on()
            led_b.off()
            uart.write('s')
            val=b'a'
        else:
            led_r.off()
            led_g.off()
            led_b.on()

    if val==b'r':          # Red Wall
        #img = img.gamma_corr(gamma=1.2,contrast=1.5,brightness=0)
        for blob in img.find_blobs([(0, 25, 5, 45, 0, 40)],pixels_threshold=50,merge=True,invert=False):
            #print("RED KE BAHAR")
            if (blob.w()>blob.h()*3 or blob.w()>150) and 10<blob.cy()<130 and 50<blob.cx()<170:
                #print("RED KE ANDAR")
                img.draw_rectangle(blob.rect(),color=(0,0,0),thickness=3)
                img.draw_cross(blob.cx(),blob.cy())
                ##print(blob.w(),blob.h())
                ##print("DIKH GAYA RED!!")
                led_r.on()
                led_g.off()
                led_b.off()
                uart.write('s')
                val=b'a'
            else:
                led_r.off()
                led_g.off()
                led_b.on()
    if val==b'c':   # Centre-ing for silver ball
        #print("OYE HOYE ENTERED CENTRING")
        #img.draw_rectangle(())

        #img=img.gamma_corr(gamma=1.15,brightness=0.15)
        balls = net1.detect(img.crop(roi=[53,10,134,134]), thresholds=[(math.ceil(0.6 * 255), 255)])
        if len(balls[1])>0:
            #print("BALL FOUND WHILE CENTRING")
            for ball in balls[1]:
                [x,y,w,h] = ball.rect()
                cx = math.floor(x+(w/2))
                cy = math.floor(y+(h/2))
                img.draw_rectangle(57,0,20,120,(0,0,0))
                if 0<cy<110 and 25<cx<95:
                    img.draw_circle((cx, cy, 12), color=(0,255,0))
                    led_r.off()
                    led_g.on()
                    led_b.off()
                    ##print("STOP HO GAYAAA")
#                    pyb.delay(100000)
                    uart.write('s')
                    #print('s')
                    val = b'a'
                else:
                    led_r.off()
                    led_g.off()
                    led_b.on()
    if val==b'x':         # red tape
        #img = img.gamma_corr(gamma=1.6,contrast=2.5,brightness=0)
        img.draw_rectangle(roi, color=(255,0,0), thickness=2)


        for blob in img.find_blobs([(15,45,20,55,0,50)],pixels_threshold=600,merge=True,invert=False,roi=roi, area_threshold=500):
            if (blob.w()>blob.h()*3 or blob.w()>220) and 110<blob.cy()<160:

                #img.draw_rectangle(53,0,134,40, colour=(0,0,255), thickness=2, fill=False)
                img.draw_rectangle(blob.rect(),color=(0,0,0),thickness=3)
                img.draw_cross(blob.cx(),blob.cy())        ##print(blob.w(),blob.h())
                led_r.off()
                led_g.off()
                led_b.off()
                led_r.on()
                #print("REDDDDDDD")
                uart.write('s')
                #print('s')
                val=b'a'
            else:

                led_r.off()
                led_g.off()
                led_b.on()
    if val==b'd':               #centre-ing for black
        balls = net2.detect(img.crop(roi=[53,10,134,134]), thresholds=[(math.ceil(0.45 * 255), 255)])
        if len(balls[1])>0:
            for ball in balls[1]:
                [x,y,w,h] = ball.rect()
                cx = math.floor(x+(w/2))
                cy = math.floor(y+(h/2))
                img.draw_rectangle(57,0,20,120,(0,0,0))
                if 57<cx<77 and cy<120:
                    img.draw_circle((cx, cy, 12), color=(0,255,0))
                    led_r.on()
                    led_g.off()
                    led_b.off()
                    uart.write('s')
                    #print('s')
                    val = b'a'
                else:
                    led_r.off()
                    led_g.off()
                    led_b.on()
#        uart.write('u')
#    else:
#        if len(balls[1])>0:
#            [x, y, w, h] = balls[1][0].rect()
#            center_x = math.floor(x + (w / 2))
#            center_y = math.floor(y + (h / 2))
#            #print('x %d\ty %d' % (center_x, center_y))
#            img.draw_circle((center_x, center_y, 12), color=colors[1], thickness=2)
#            if center_x>110 and center_x<140:
#                led_r.on()
#                led_g.off()
#                led_b.off()
#                uart.write('b')
#        if len(balls[2])>0:
#            [x, y, w, h] = balls[2][0].rect()
#            center_x = math.floor(x + (w / 2))
#            center_y = math.floor(y + (h / 2))
#            #print('x %d\ty %d' % (center_x, center_y))
#            img.draw_circle((center_x, center_y, 12), color=colors[2], thickness=2)
#            if center_x>110 and center_x<140:
#                led_r.off()
#                led_g.on()
#                led_b.off()
#                uart.write('s')

    ##print(balls)
#    for i, detection_list in enumerate(net.detect(img, thresholds=[(math.ceil(min_confidence * 255), 255)])):
#        if (i == 0): continue # background class
#        if (len(detection_list) == 0): continue # no detections for this class?

#        #print("********** %s **********" % labels[i])
#        for d in detection_list:
#            [x, y, w, h] = d.rect()
#            center_x = math.floor(x + (w / 2))
#            center_y = math.floor(y + (h / 2))
#            #print('x %d\ty %d' % (center_x, center_y))
#            img.draw_circle((center_x, center_y, 12), color=colors[i], thickness=2)
#            if labels[i]=='black' and center_x>110 and center_x<140:
#                led_r.on()
#                led_g.off()
#                led_b.off()
#                uart.write('b')
#            elif labels[i]=='silver' and center_x>110 and center_x<140:
#                led_r.off()
#                led_g.on()
#                led_b.off()
#                uart.write('s')
#            else:
#                led_r.off()
#                led_g.off()
#                led_b.on()
#                uart.write('u')

    ##print(clock.fps(), "fps", end="\n\n")
