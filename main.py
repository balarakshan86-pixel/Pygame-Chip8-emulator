import pygame
import sys
import random
from button import Button
import time
from pathlib import Path
import os



pygame.init()



#display and clock
screen = pygame.display.set_mode((640,480))
display = pygame.Surface((64,32))
pygame.display.set_caption("CHIP-8")
clock = pygame.time.Clock()

#memory creation -> 4KB
memory = []
for i in range(4096):
    memory.append([])

#display creation
display_value = []                        
for j in range(33):
    display_value.append([])
    for i in range(65):
        display_value[j].append(0)



#Registers
PC =0x200

#loading in memory
I = 0x200
with open("game_name.txt","r") as g:
    name = g.read()
with open(name,"rb") as f:
    while (byte := f.read(1)):
        memory[I].append((byte))
        I += 1


#loading font
font_data =[0xF0, 0x90, 0x90, 0x90, 0xF0, 
0x20, 0x60, 0x20, 0x20, 0x70, 
0xF0, 0x10, 0xF0, 0x80, 0xF0, 
0xF0, 0x10, 0xF0, 0x10, 0xF0, 
0x90, 0x90, 0xF0, 0x10, 0x10, 
0xF0, 0x80, 0xF0, 0x10, 0xF0, 
0xF0, 0x80, 0xF0, 0x90, 0xF0, 
0xF0, 0x10, 0x20, 0x40, 0x40, 
0xF0, 0x90, 0xF0, 0x90, 0xF0, 
0xF0, 0x90, 0xF0, 0x10, 0xF0, 
0xF0, 0x90, 0xF0, 0x90, 0x90, 
0xE0, 0x90, 0xE0, 0x90, 0xE0, 
0xF0, 0x80, 0x80, 0x80, 0xF0, 
0xE0, 0x90, 0x90, 0x90, 0xE0, 
0xF0, 0x80, 0xF0, 0x80, 0xF0, 
0xF0, 0x80, 0xF0, 0x80, 0x80 ]
for j,i in enumerate(font_data):
    memory[j].append(bytes.fromhex(f"{i:02x}"))

#display
def draw(x,y,clear = False):
    if clear:
        for j in range(y):
            for i in range(x):
                display_value[j][i] = 0
    else:
        for j in range(y):
            for i in range(x):
                # print(display_value[i][j])
                if display_value[j][i] == 0:
                    pygame.draw.rect(display,("#00203F"),pygame.Rect(i,j,1,1))
                elif display_value[j][i] == 1:
                    pygame.draw.rect(display,("#ADEFD1"),pygame.Rect(i,j,1,1))


C = 25
box_size = 40
buttons = []
button_text = [
    ["1","2","3","C"],
    ["4","5","6","D"],
    ["7","8","9","E"],
    ["A","0","B","F"]
]
for y in range(4):
    for x in range(4):
        buttons.append(Button(40,button_text[y][x],(241-C)+(box_size*x)+2,320+(box_size*y)+2))

#keyboard
def draw_keyboard(box_size,n,screen):
    for i in range(n-1):
        pygame.draw.line(screen,"#DDA94B",((281-C)+(box_size*i),320),((281-C)+(box_size*i),320+(n*box_size)),3)
        pygame.draw.line(screen,"#DDA94B",((241-C),360+(box_size*i)),((241-C)+(n*box_size),360+(box_size*i)),3)
    for i in buttons:
        if i.draw(screen) != None:
            return i.draw(screen)
        
BACK = Button(140,"BACK",0,325,2,50)


                

#main class
class Instruction():
    def __init__(self):
        self.registers = []   #all variables are converted to base 10 to avoid confusion
        self.stack = []
        self.delay_timer = 0

        #initializing registers
        for i in range(16):
            self.registers.append(0)
            
    def Jump(self,ins):
        self.pc = int((ins)[1:],16)

    def Set(self,ins,n):
        if n == 1:
            index = int((ins)[1],16)
            self.registers[index] = int((ins)[2:],16)
        else:
            x = int(ins[1],16)
            y = int(ins[2],16)
            
            if ins[-1] == "0":
                self.registers[x] = self.registers[y]
            elif ins[-1] =="1" :
                self.registers[x] |= self.registers[y]
            elif ins[-1] == "2":
                self.registers[x] &= self.registers[y]
            elif ins[-1] == "3":
                self.registers[x] ^= self.registers[y]

            elif ins[-1] == "4":
                self.registers[x] += self.registers[y]
                if self.registers[x] > 255:
                    self.registers[x] -= 256
                    self.registers[15] = 1

                else:
                    self.registers[15] = 0

            elif ins[-1] == "5":
                self.registers[x] -= self.registers[y]
                if self.registers[x] < 0:
                    self.registers[15] = 0
                    self.registers[x] %= 256 #modulo wrap up for -ve values
                else:
                    self.registers[15] =1
                
            elif ins[-1] == "7":
                self.registers[x] = -self.registers[x]
                self.registers[x] += self.registers[y]
                if self.registers[x] < 0:
                    self.registers[15] = 0
                    self.registers[x] %= 256 #modulo wrap up for -ve values
                else:
                    self.registers[15] =1

            elif ins[-1] == "6":
                self.registers[x] = self.registers[y]
                self.registers[15] = int(format(self.registers[x],"032b")[-1])
                self.registers[x] >>= 1  #right shift of binary digits => division by 2

            elif ins[-1] == "e":
                self.registers[x] = self.registers[y]
                self.registers[15] = int(format(self.registers[x],"032b")[0])
                self.registers[x] <<= 1 #left shift of binary digits => multiplication by 2
                if self.registers[x] > 255:
                    self.registers[x] %= 256 #modulo wrap up for -ve values

    def random(self,ins):
        limit = int(ins[-2:],16)
        x = int(ins[1],16)
        r = random.randrange(0,limit)
        self.registers[x] = limit & r



    def Add(self,ins):
        index = int((ins[1]),16)
        self.registers[index] += int((ins[2:]),16)
        if self.registers[index] > 255:
            self.registers[index] -= 256


    def Set_index(self,ins):
        self.I = int((ins)[1:],16)
    
    def subroutine(self,ins,n):
        if  n == 1:
            self.stack.append(self.pc)
            self.Jump(ins)
            
        else:
            self.pc = int(self.stack.pop())

    def check(self,ins):
        if ins[0] == "3" and self.registers[int(ins[1],16)] == int(ins[2:],16):
            self.pc +=2
        elif ins[0] == "4" and self.registers[int(ins[1],16)] != int(ins[2:],16):
            self.pc +=2
        elif ins[0] == "5" and self.registers[int(ins[1],16)] == self.registers[int(ins[2],16)]:
            self.pc +=2 
        elif ins[0] == "9" and self.registers[int(ins[1],16)] != self.registers[int(ins[2],16)]:
            self.pc +=2 

    def add_to_index(self,ins):
        self.I += self.registers[int(ins[1],16)]
    
    def binary_coded(self,ins):
        x = int((ins)[1],16)
        dec_str = f"{self.registers[x]:03d}"
        for i in range(len(dec_str)):
            memory[self.I+i] = [bytes.fromhex(f"{int(dec_str[i]):02x}")]
          
        
          
    def store(self,ins):
        x = int((ins)[1],16)
        for i in range(x+1):
            memory[self.I+i] = [bytes.fromhex(f"{self.registers[i]:02x}")]
        
    def load(self,ins):
        x = int((ins)[1],16)
        for i in range(x+1):
            try:
                self.registers[i] = int(memory[self.I+i][0].hex(),16)
            except:
                print(self.I + i)



    def timer(self,ins,mode):
        x = int(ins[1],16)
        if mode == 1:
            self.registers[x] = self.delay_timer
        elif mode == 2:
            self.delay_timer = self.registers[x]
            

    def Draw(self,ins,display):
        self.registers[15] = 0
        self.draw = True
        x= int((ins)[1],16)
        y = int((ins)[2],16)
        n = int((ins)[3],16)
        x_pos = self.registers[x] % 64
        y_pos = self.registers[y] % 32
        for j in range(n):
            byte = memory[self.I+j][0]
            for i,k in enumerate(bin((byte)[0])[2:].zfill(8)):
                k = int(k)
                if x_pos+i <= 64 and y_pos+j <=32:
                    if k ==1:
                        if display[y_pos+j][x_pos+i] == 1:
                            self.registers[15] = 1
                        display[y_pos+j][x_pos+i] ^= k
                
                    
                    
                
            
      
    
                


    
    def process(self,draw,ins,display,pc,key_value):
        ins = ins.lower()
        self.pc = pc
        self.key_value = key_value
        if ins == "00e0":
            draw(65,33,True)
        elif ins[0] == "1":
            self.Jump(ins)
        elif ins[0] == "6":
            self.Set(ins,1)
        elif ins[0] == "7":
            self.Add(ins)
        elif ins[0] =="a":
            self.Set_index(ins)
        elif ins[0] == "d":
            self.Draw(ins,display)
        elif ins[0] == "2":
            self.subroutine(ins,1)
        elif ins[0] == "0":
            self.subroutine(ins,0)
        elif ins[0] == "3" or ins[0] == "4" or ins[0] == "5" or ins[0] =="9":
            self.check(ins)
        elif ins[0] == "8":
            self.Set(ins,2)
        elif ins[0] == "c":
            self.random(ins)
        elif ins[0] == "f":
            if ins[-1] == "e":
                self.add_to_index(ins)

            elif ins[-1] == "3":
                self.binary_coded(ins)
            
            elif ins[-2:] == "55":
                self.store(ins)

            elif ins[-2:] == "65":
                self.load(ins)

            elif ins[-2:] == "07":
                self.timer(ins,1)

            elif ins[-2:] == "15":
                self.timer(ins,2)
             

            elif ins[-1] == "a":
                if self.key_value == None:
                    self.pc -= 2
                else:
                    self.registers[int(ins[1],16)] = self.key_value
            elif ins[-1] == "9":
                self.I = self.registers[int(ins[1],16)] * 5
    

        elif ins[0] == "e" and pygame.key.get_pressed():
            if ins[-1] == "e":
                if self.key_value == self.registers[int(ins[1],16)]:
                    self.pc +=2
            elif ins[-2] == "a":
                if self.key_value != self.registers[int(ins[1],16)]:
                    self.pc +=2
        else:
            print(ins)
      
            

        
        return self.pc
        

instruction = Instruction()

count = 0



#main loop
start = False
start_time = 0
back_timer = 0
while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()


    #button.draw(screen)
    key_value = draw_keyboard(box_size,4,screen)
    if BACK.draw(screen) != None:
        back_timer = time.perf_counter()
        os.popen("python ui.py")
        

    if back_timer !=0 and (time.perf_counter()-back_timer) > 0.3:
        pygame.quit()
        sys.exit()

        
    
    
    for i in range(10):
        if memory[PC] != []:
            a = (memory[PC][0]+memory[PC+1][0]).hex()
            PC += 2  #incrementing -> next instruction location
            PC = instruction.process(draw,a,display_value,PC,key_value)

     
    if instruction.delay_timer > 0:
        if start == True:
            start_time = time.perf_counter()
            start = False
        if (time.perf_counter()) - start_time >= 1:
            instruction.delay_timer -= 60
            if instruction.delay_timer < 0:
                instruction.delay_timer = 0
            
            start_time = time.perf_counter()
    

            
    
    
   
    #drawing
    draw(65,33)
    
    screen.blit(pygame.transform.scale(display,(640,320)),(0,0))
    

    pygame.display.flip()
    clock.tick(60)
    



    
