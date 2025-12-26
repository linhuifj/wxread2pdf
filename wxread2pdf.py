#!/usr/bin/env python3
# -*- coding: utf-8 -*-
#author: linhui
#date: 2023-01-19

import pyautogui
import mss
import mss.tools
from PIL import Image
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen import canvas
import os

WANT_WIDTH = 1650/3
WANT_HEIGHT = 2200/3

class bcolors:
    HEADER = '\033[95m'
    OKBLUE = '\033[94m'
    OKCYAN = '\033[96m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'

#print usage messages in BOLD color
print(bcolors.BOLD + 'Usage: fontsize 17, max margin, mac screen only' + bcolors.ENDC)

#check if the folder './pngs' exists, if not, create one
if not os.path.exists('./pngs'):
    os.makedirs('./pngs')
else:
    #remove everything from ./pngs
    for the_file in os.listdir('./pngs'):
        file_path = os.path.join('./pngs', the_file)
        try:
            if os.path.isfile(file_path):
                os.remove(file_path)
        except Exception as e:
            print(e)
            


#get the position of the mouse
#return if the user press Ctrl-C
def get_position():
    print("Press Ctrl-C to quit.")
    try:
        while True:
            x, y = pyautogui.position()
            positionStr = "X: " + str(x).rjust(4) + " Y: " + str(y).rjust(4)
            print(positionStr, end='')
            print('\b' * len(positionStr), end='', flush=True)
    except KeyboardInterrupt:
        print("\nDone.")
    return x,y #return the position of the mouse
#print the message with HEADER: 'now get the left top conor of the window'
print (bcolors.HEADER + 'now get the left top conor of the window' + bcolors.ENDC)

tl_x, tl_y = get_position()
#print the message with OKGREEN 
print (bcolors.OKGREEN + 'left top corner is: ' + bcolors.ENDC, tl_x, tl_y)

#print the message with HEADER: 'now get the right bottom conor of the window'
print (bcolors.HEADER + 'now get the right bottom conor of the window' + bcolors.ENDC)
br_x, br_y = get_position()
#print the message with OKGREEN
print (bcolors.OKGREEN + 'right bottom corner is: ' + bcolors.ENDC, br_x, br_y)
#input the num of pages in OKBLUE
pagenum = input(bcolors.OKBLUE + 'input the num of pages: ' + bcolors.ENDC)

#calculate the width and height of the window
width = br_x - tl_x
height = br_y - tl_y
print ('width is: ', width)
print ('height is: ', height)

#move the mouse to the right bottom corner of the window
#and drag the mouse so the size of the window is of wanted size
pyautogui.moveTo(br_x, br_y)
pyautogui.dragTo(tl_x + WANT_WIDTH, tl_y + WANT_HEIGHT, button='left')
#print the current window size
print ('current window size is: ', WANT_WIDTH, WANT_HEIGHT)

#move the mouse away from the window
pyautogui.moveTo(tl_x + WANT_WIDTH + 30, tl_y + WANT_HEIGHT + 30)

#clickposition is the position of the mouse
clickposition = pyautogui.position()

with open("screenshots.pdf", "wb") as f:
    custom_size = (WANT_WIDTH, WANT_HEIGHT)
    page = 0
    lastimg = None
    c = canvas.Canvas(f, pagesize=custom_size)
    while page < int(pagenum):
        #take snapshot of the window
        #im = pyautogui.screenshot()#region=(tl_x, tl_y, WANT_WIDTH, WANT_HEIGHT))
        #take screenshot from tl_x, tl_y, with width and height
        #the screen is on another screen, so the position is not correct
        #use mss to take screenshot
        with mss.mss() as sct:
            monitor = {"top": tl_y, "left": tl_x, "width": WANT_WIDTH, "height": WANT_HEIGHT}
            im = sct.grab(monitor)
            if lastimg is not None and lastimg == im.rgb:
                print (bcolors.WARNING + 'same image, break' + bcolors.ENDC)
                break
            lastimg = im.rgb
            #save the image
            mss.tools.to_png(im.rgb, im.size, output="pngs/" + str(page) + ".png")  
            img = Image.frombytes("RGB", im.size, im.bgra, "raw", "BGRX")
            tmpjpg = "temp_" + str(page) + ".jpg"
            # Convert to grayscale
            img = img.convert("L")
            #save tmpjpg, overwrite if exists
            img.save(tmpjpg, "JPEG", quality=100)
            c.drawImage(tmpjpg, 0, 0, width=WANT_WIDTH, height=WANT_HEIGHT)
            c.showPage()
            os.remove(tmpjpg)

        #print the message with OKCYAN: saved page $page
        print (bcolors.OKBLUE + 'saved page ' + str(page) + bcolors.ENDC)
        #get the current mouse position, compare ith with clcikposition, if not equal, break
        currentposition = pyautogui.position()
        if currentposition != clickposition:
            #print the message with WARNING
            print (bcolors.FAIL + 'mouse moved, break' + bcolors.ENDC)
            break
        #press the right arrow key
        pyautogui.press('right')
        #pyautogui.click()
        #sleep 1 second
        pyautogui.sleep(1)    
        page += 1
    #print success message with WARNING color
    #if page == pagenum: print success
    if page == int(pagenum):
        print (bcolors.BOLD + 'success' + bcolors.ENDC)
    else:
        print (bcolors.FAIL + 'failed' + bcolors.ENDC)
    c.save()