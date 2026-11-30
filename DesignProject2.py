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


onPin = 20
buttonPin = 15
ledPin = 16
ledStripPin = 20
micPin = 26
speakerPin = 15

sdaPin = 0
sclPin = 1

sckPin = 10
misoPin = 12
mosiPin = 11
csPin = 13
rstPin = 14


onOff = Pin(onPin, Pin.OUT)
button = Pin(buttonPin, Pin.IN, Pin.PULL_DOWN)
led = Pin(ledPin, Pin.OUT)
ledStrip = NeoPixel(Pin(ledStripPin), 8)
mic = ADC(Pin(micPin))
speaker = PWM(Pin(speakerPin))

i2c = I2C(0, sda = Pin(sdaPin), scl=Pin(sclPin), freq = 40000)
i2cAddr = i2c.scan()[0]
lcd = I2cLcd(i2c, i2cAddr, 2, 16)

scanner = MFRC522(spi_id=1, sck=sckPin, miso=misoPin, mosi=mosiPin, cs=csPin, rst=rstPin)

class player:
    def __init__(self, uid):
        self.uid = uid
        self.score = 0
        self.winCon = False
        self.level = 0
        self.speed = 0

    def getID(self):
        return self.uid
    def getScore(self):
        return self.score
    def getLevel(self):
        return self.level
    def getSpeed(self):
        return self.speed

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

def lcdType(lcd, text, delay = 0.01):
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
    while(True):#button.value() == 1):
        (stat, tag_type) = scanner.request(scanner.REQIDL)
        if stat == scanner.OK:
            (stat, rfidVal) = scanner.SelectTagSN()
            if(rfidVal in idList):
                print("Player already registered")
            else:
                playList.append(player(rfidVal))
                idList.append(rfidVal)
    if(len(rfidList) == 0):
        print("No players registered, please register players")
        rfidScan()
    return playList, idList

def game(level, playNum, s): #level - list containing scale, p - player number in list, s - speed
    #print to LCD screen
    lcdType(lcd, f"Player {playNum + 1} clocked into shift, get ready to tune this instrument")
    lcd.clear()
    lcdType(lcd, "here is your note, make sure you get this right")
    correctNote = randint(0, level.length()-1)
    currNote = 0
    while(button.value() == 0):
        speed = s
        for i in range(len(level)*2-1):
            if(i < len(level)):
                currNote = i
            if(i >= len(level)):
                currNote = len(level) - (i - len(level) + 1)
            speaker.freq(level[currNote])
            for i in range(5):
                if(mic.read_u16() > 50000):
                    change = round(((mic.read_u16() - 50000)/1000), 3)  #tune these numbers, random guess rn
                    speed += uniform(-change, change)
                sleep(speed/5)
    while(button.value() == 1):
        led.on()
    if(currNote == correctNote):
        p.changeScore(1)
        #some message
    else:
        p.changeScore(-1)
        #some message


while True:
    #prints first time switch is turned on, while loop runs after until turned of
    if(onOff.value() == 1):
        lcdType(lcd, """You are an employee at a music factory. Your job is to tune the instruments that are being produced. 
It is promotion season and everyone is fighting for the limited spot, so you better perform well. 
It takes a lot of effort to tune to the right pitch, and your coworkers will be working to sabotage you.
   Good luck!""")
        playerList = []
        rfidList = []
        anyWin = False
        lcdType(lcd, "Welcome")
    playerList, rfidList = rfidScan()
    #main game loop
    p = 0
    tot = 0
    while(anyWin == False):
        p = tot % len(playerList)
        game(playerList[p].getLevel(), playerList[p], playerList[p].getSpeed())
        tot += 1
