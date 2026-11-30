import pygame
import time

class Button():
    def __init__(self,length,text,x,y,mode = 1,breadth = 1,font = 1):
        self.length = length - 5
        self.x,self.y = x,y
        self.text = text 
        pygame.font.init()
        self.font = pygame.font.Font(filename="font.ttf", size=40)
        self.main_surf = self.font.render(self.text,True,(0,0,0))
        self.main_colour = "#ACC7B4"
        self.switch_colour = "#02343F"
        self.colour = self.main_colour

        self.mode = mode
        self.breadth = breadth

        if not self.text.isdigit():
            self.text = self.text.lower()
       
        
        #rect
        if self.mode == 1:
             self.rect = pygame.Rect(self.x,self.y,self.length,self.length)
             self.value = int(self.text,16)
        else:
             self.rect = pygame.Rect(self.x,self.y,self.length,self.breadth)   
             self.value = self.text

    def draw(self,display):
        self.colour = self.main_colour
        if self.mode == 1:
            if self.rect.collidepoint(pygame.mouse.get_pos()[0],pygame.mouse.get_pos()[1]):
                if pygame.mouse.get_just_pressed()[0]:
                    self.colour = self.switch_colour
                    return self.value
                elif pygame.mouse.get_just_released()[0]:
                    self.colour = self.main_colour

            key1 = pygame.key.get_pressed()
            key2 = pygame.key.get_just_released()
            if key1[eval(f"pygame.K_{self.text}")]:
                self.colour = self.switch_colour
                return self.value
            if key2[eval(f"pygame.K_{self.text}")]:
                self.colour = self.main_colour
        elif self.mode == 2:
            if self.rect.collidepoint(pygame.mouse.get_pos()[0],pygame.mouse.get_pos()[1]):
                if pygame.mouse.get_just_pressed()[0]:
                    self.colour = self.switch_colour
                    return self.value
                elif pygame.mouse.get_just_released()[0]:
                    self.colour = self.main_colour
                else:
                    self.colour = "#1E4174"

        else: 
            self.colour = "#1E4174"
            self.main_surf = self.font.render(self.text,True,"#DDA94B")


        pygame.draw.rect(display,self.colour,self.rect)
        display.blit(self.main_surf,(self.x,self.y-7))

                

       

        
        