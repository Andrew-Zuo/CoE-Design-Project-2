###Bing Chiling Batallion - Design Project 2: Music Game
#You are an employee at a music factory. Your job is to tune the instruments that are being produced.
#It is promotion season and everyone is fighting for the limited spot, so you better perform well
#It takes a lot of effort to tune to the right pitch, and your coworkers will be working to sabotage you.
#Good luck!
from machine import Pin, ADC, PWM, I2C
from neopixel import NeoPixel
from mfrc522 import MFRC522
from pico_i2c_lcd import I2cLcd
from time import sleep
from random import randint, uniform


onOffPin = 20
buttonPin = 15
ledPin = 16
ledStripPin = 2
micPin = 26
speakerPin = 3

sdaPin = 0
sclPin = 1

sckPin = 10
misoPin = 12
mosiPin = 11
csPin = 13
rstPin = 14


onOff = Pin(onOffPin, Pin.OUT)
button = Pin(buttonPin, Pin.IN, Pin.PULL_UP)
led = Pin(ledPin, Pin.OUT)
ledStrip = NeoPixel(Pin(ledStripPin), 8)
mic = ADC(Pin(micPin))
speaker = PWM(Pin(speakerPin))

i2c = I2C(0, sda = Pin(sdaPin), scl=Pin(sclPin), freq = 40000)
i2cAddr = i2c.scan()[0]
lcd = I2cLcd(i2c, i2cAddr, 2, 16)

off = (0, 0, 0) #Off
red = (255, 0, 0)#Red
orange = (255, 165, 0) #Orange
yellow = (255, 255, 0) #Yellow
green = (0, 255, 25)#Green
blue = (0, 0, 255)#Blue
purple = (128, 0, 128) #Purple
magenta = (255, 0, 255) #Magenta
white = (255, 255, 255) #White
stripList = [red, orange, yellow, green, blue, purple, magenta, white]

scanner = MFRC522(spi_id=1, sck=sckPin, miso=misoPin, mosi=mosiPin, cs=csPin, rst=rstPin)

CMaj = [131, 147, 165, 175, 196, 220, 247, 262]
EbMaj = [156, 175, 196, 208, 233, 262, 294, 311]
Amin = [110, 123, 131, 147, 165, 175, 196, 220]
Chromatic = [131, 139, 147, 156, 165, 175, 185, 196]
levelList = [CMaj, EbMaj, Amin, Chromatic]

class player:
    def __init__(self, uid):
        self.uid = uid
        self.score = 0
        self.winCon = False
        self.level = 0
        self.speed = .5

    def getID(self):
        return self.uid
    def getScore(self):
        return self.score
    def getLevel(self):
        return self.level
    def getSpeed(self):
        return self.speed

    def setID(self, uid):
        self.uid = uid
    def setScore(self, score):
        self.score = score
    def setLevel(self, level):
        self.level = level
    def setSpeed(self, speed):
        self.speed = speed

    def changeLevel(self, levelChange):
        self.level += levelChange
    def changeSpeed(self, speedChange):
        self.speed += speedChange
    def changeScore(self, points):
        self.score += points
    def win(self):
        self.winCon = True

    def toString(self):
        return f"Player ID: {self.uid}, Score: {self.score}"
    def checkWin(self):
        return self.winCon

def clearStrip():
    ledStrip[0] = off
    ledStrip[1] = off
    ledStrip[2] = off
    ledStrip[3] = off
    ledStrip[4] = off
    ledStrip[5] = off
    ledStrip[6] = off
    ledStrip[7] = off
    ledStrip.write()

def lcdType(lcd, text, delay = 0.05):
    words =  text.split(' ')
    count = 16
    line = False
    for word in words:
        word = word + " "
        length = len(word)
        charLeft = count - length
        if(charLeft < 0 and length <= 16):
            lcd.putstr(' '*count)
            count = 16
            if(line):
                lcd.clear()
            line = not(line)
        for i in word:
            lcd.putstr(i)
            count -= 1
            sleep(delay)
    sleep(0.5)
    lcd.clear()

def rfidScan(): #scan RFID, num players, create objects
    playList = []
    idList = []
    scanner.init()
    while(button.value() == 1):
        (stat, tag_type) = scanner.request(scanner.REQIDL)
        if stat == scanner.OK:
            (stat, rfidVal) = scanner.SelectTagSN()
            if(rfidVal in idList):
                lcdType(lcd, "Player already registered.")
            else:
                lcdType(lcd, "Player successfully registered.")
                playList.append(player(rfidVal))
                idList.append(rfidVal)
    if(len(idList) == 0):
        lcdType(lcd, "No players registered, please register players")
        playList, idList = rfidScan()
    return playList, idList

def game(level, playNum, s): #level - list containing scale, p - player number in list, s - speed
    #print to LCD screen
    lcdType(lcd, f"Player {playNum + 1} clocked into shift, get ready to tune this instrument!")
    lcdType(lcd, "Here is your note.")
    correctNote = randint(0, len(level)-1)
    speaker.freq(level[correctNote])
    speaker.duty_u16(32768)
    sleep(0.75)
    speaker.duty_u16(0)
    lcdType(lcd, "Okay, here we go.")
    sleep(0.15)
    currNote = 0
    end = False
    change = 0
    tries = 0
    speed = s
    while(button.value() == 1 or tries < 3):
        speaker.duty_u16(32768)
        if(button.value() == 0):
            end = True
            break
        for i in range(len(level)*2-2):
            if end:
                break
            if(button.value() == 0):
                end = True
                break
            if(i < len(level)):
                currNote = i
                if(currNote != 0):
                    ledStrip[currNote] = stripList[currNote]
                    ledStrip[currNote - 1] = off
                else:
                    ledStrip[currNote] = stripList[currNote]
                    ledStrip[currNote + 1] = off
                ledStrip.write()
            elif(i >= len(level)):
                currNote = len(level) - (i - len(level) + 2)
                if(currNote != len(level)-1):
                    ledStrip[currNote] = stripList[currNote]
                    ledStrip[currNote + 1] = off
                else:
                    ledStrip[currNote] = stripList[currNote]
                ledStrip.write()
            speaker.freq(level[currNote])
            if(button.value() == 0):
                end = True
                break
            if(mic.read_u16() > 40000):
                change = round(((mic.read_u16())/200000), 3)  #tune these numbers, random guess rn
                if(speed - change <= playerList[p].getSpeed()*.25):
                    speed += uniform(0, change)
                elif(speed + change >= playerList[p].getSpeed()*3):
                    speed += uniform(-change, 0)
                else:
                    speed += uniform(-change, change)
            if(button.value() == 0):
                end = True
                break
            for i in range(5):
                sleep(speed/5)
                if(button.value() == 0):
                    end = True
                    break
            print(f"Change: {change}, Speed: {speed}, Level: {mic.read_u16()}")
        tries += 1
    sleep(0.25)
    speaker.duty_u16(0)
    while(button.value() == 0):
        led.on()
    led.off()
    clearStrip()
    if tries == 3:
        if(playerList[p].getScore >= 1):
            playerList[p].changeScore(-1)
        playerList[p].changeSpeed(.3)
        lcdType(lcd, "You can't take that long!")
    elif(currNote == correctNote):
        playerList[p].changeScore(1)
        if(playerList[p].getLevel() == len(levelList) - 1):
            playerList[p].setLevel(0)
            playerList[p].changeSpeed(-0.3 if playerList[p].getSpeed() >= 0.45 else -(playerList[p].getSpeed()-.15) )
        else:
            playerList[p].changeLevel(1)
            playerList[p].changeSpeed(-.1 if playerList[p].getSpeed() >= 0.25 else -(playerList[p].getSpeed()-.15))
        lcdType(lcd, "Correct! One point towards that promotion")
    else:
        if(playerList[p].getScore() >= 1):
            playerList[p].changeScore(-1)
        playerList[p].changeSpeed(.2)
        lcdType(lcd, "Incorrect. Your boss didn't like that...")
    lcdType(lcd, f"Player {playNum + 1}: {playerList[playNum].getScore()}")


while True:
    #prints first time switch is turned on, while loop runs after until turned of
    if(True):#onOff.value() == 1):
        '''
        lcdType(lcd, """You are an employee at a music factory. Your job is to tune the instruments that are being produced. 
It is promotion season and everyone is fighting for the limited spot, so you better perform well. 
It takes a lot of effort to tune to the right pitch, and your coworkers will be working to sabotage you.
   Good luck!""")
        '''
        clearStrip()
        playerList = []
        rfidList = []
        anyWin = False
        lcdType(lcd, "Welcome! Please Scan In.")
    playerList, rfidList = rfidScan()
    #main game loop
    p = 0
    tot = 0
    while(anyWin == False):
        p = tot % len(playerList)
        game(levelList[playerList[p].getLevel()], p, playerList[p].getSpeed())
        if(playerList[p].getScore() >= 5):
            playerList[p].win()
            anyWin = True
        tot += 1
    lcdType(lcd, f"Congratulations Player {p + 1} for getting that promotion!!! Better luck next time everyone else.")
