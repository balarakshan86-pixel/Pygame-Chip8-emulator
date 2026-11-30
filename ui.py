import pygame
import sys
from button import Button
import time
import os
import psycopg
from pathlib import Path


#ui loading
main_display = pygame.display.set_mode((640,380))
pygame.display.set_caption("chip-8")
CLOCK = pygame.time.Clock()

#sql 
CON = "connection string"  #I used postgres neon db

ROMS = []



buttons = []


TITLE = Button(365,"CHIP-8 EMULATOR",175,0,3,50)
LOAD_FONT = Button(365,"LOADING",175,0,3,50)

value = None
start_time = 0


#main loop
while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

    main_display.fill(("#00203F"))
    TITLE.draw(main_display)



    if ROMS != []:
        for i in buttons:
            value =  i.draw(main_display)
            if value != None:
                with open("game_name.txt","w") as g:
                    g.write(value)

                #downloading game file
                if not Path(value).exists():
                    with psycopg.connect(CON) as conn:
                        with conn.cursor() as cur:
                            cur.execute("select data from files where name = %s",(value.upper(),))
                            row = cur.fetchone()
                        data = row[0]
                    data = bytes(data)
                    Path(value).write_bytes(data)
                

                    


                os.popen("python main.py")
                start_time = time.perf_counter()

        if start_time != 0 and (time.perf_counter() - start_time) >= 0.6:
            pygame.quit()
            sys.exit()
    else:
        with psycopg.connect(CON) as conn:
            with conn.cursor() as cur:
                cur.execute("select name from files;")
                file_name = cur.fetchall()
                for i in file_name:
                    ROMS.append(i[0])
        for i in range(len(ROMS)):
            if len(ROMS[i]) < 10:
                buttons.append(Button(300,ROMS[i],180,80+60*i,2,50))
            else:
                buttons.append(Button(450,ROMS[i],180,80+60*i,2,50))


    pygame.display.flip()
    CLOCK.tick(60)


    
