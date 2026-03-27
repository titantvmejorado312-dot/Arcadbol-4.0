import turtle
import random
import time
import os

# --- CONFIGURACIÓN DE PANTALLA ---
v = turtle.Screen()
v.bgcolor("#1a1a1a")
v.setup(600, 800)
v.tracer(0)

# --- SISTEMA DE DATOS ---
SAVE_FILE = "torreta_pro_final.txt"

def guardar():
    try:
        with open(SAVE_FILE, "w") as f:
            f.write(f"{pts_banco},{int(h_tp)},{int(h_arma)},{int(h_vel)},{vidas}")
    except: pass

def cargar():
    if os.path.exists(SAVE_FILE):
        try:
            with open(SAVE_FILE, "r") as f:
                d = f.read().split(",")
                return int(d[0]), d[1]=="1", d[2]=="1", d[3]=="1", int(d[4])
        except: return 0, False, False, False, 5
    return 0, False, False, False, 5

# Inicialización de variables
pts_banco, h_tp, h_arma, h_vel, vidas = cargar()
pts_partida, vivo, tienda_abierta = 0, False, False
inmortal, modo_sandbox, super_laser = False, False, False
balas_enemigas, tiros_jugador, objetos_sandbox = [], [], []
jefe_activo = None
vida_jefe, cd_tp = 0, 0

# --- MOTORES DE DIBUJO ---
t = turtle.Turtle(); t.hideturtle(); t.penup()
p = turtle.Turtle(); p.hideturtle(); p.penup()

def dibujar_jugador():
    p.clear()
    p.color("#333333")
    p.goto(p.xcor() - 20, p.ycor() - 15)
    p.begin_fill()
    for _ in range(2): p.forward(40); p.left(90); p.forward(30); p.left(90)
    p.end_fill()
    p.color("#666666" if not super_laser else "magenta")
    p.goto(p.xcor() + 15, p.ycor() + 15)
    p.begin_fill()
    for _ in range(2): p.forward(10); p.left(90); p.forward(25); p.left(90)
    p.end_fill()

def txt(texto, x, y, tam=10, col="white", align="center"):
    t.goto(x, y); t.color(col)
    t.write(texto, align=align, font=("Courier", tam, "bold"))

# --- MENÚS ---
def menu():
    global vivo, pts_partida, jefe_activo, tienda_abierta
    vivo = False; jefe_activo = None; tienda_abierta = False
    t.clear(); p.hideturtle()
    for x in balas_enemigas + tiros_jugador + objetos_sandbox: x.hideturtle()
    balas_enemigas.clear(); tiros_jugador.clear(); objetos_sandbox.clear()
    
    txt("TORRETA: DEFENSE PRO", 0, 220, 24, "red")
    txt(f"BANCO: ${pts_banco}", 0, 170, 18, "yellow")
    
    txt("[ ADMIN ]", -200, 350, 10, "#ff4d4d")
    txt("[ CANJEAR ]", 0, 350, 10, "white")
    txt("[ TIENDA ]", 200, 350, 10, "gold")
    txt(">> TOCA EL CENTRO PARA INICIAR <<", 0, -50, 14, "green")
    v.update()

def mostrar_tienda():
    global tienda_abierta
    tienda_abierta = True; t.clear()
    txt("--- TIENDA ARMAMENTISTA ---", 0, 210, 16, "gold") 
    txt(f"SALDO DISPONIBLE: ${pts_banco}", 0, 160, 13, "#2ecc71")
    txt("1. Teleport ($1000)\n2. Cañón ($1500)\n3. Motor ($1500)\n4. +1 Vida ($500)", 0, 10, 12, "white")
    txt("<< TOCAR ABAJO PARA SALIR >>", 0, -180, 10, "red")
    v.update()

def iniciar():
    global vivo, pts_partida; vivo = True; pts_partida = 0
    p.goto(0, -320); dibujar_jugador(); p.showturtle(); actualizar()

# --- CONTROL TÁCTIL ---
def tocar(x, y):
    global vivo, pts_banco, h_tp, h_arma, h_vel, vidas, tienda_abierta, cd_tp
    if not vivo:
        if y > 300:
            if x < -100:
                c = v.textinput("ADMIN", "Clave:")
                if c == "27/11/2013":
                    op = v.textinput("MENU", "1:+50k 2:Dios 3:Sandbox 4:Laser 5:Reset")
                    if op=="1": pts_banco+=50000
                    elif op=="2": global inmortal; inmortal=not inmortal
                    elif op=="3": global modo_sandbox; modo_sandbox=not modo_sandbox
                    elif op=="4": global super_laser; super_laser=not super_laser
                    elif op=="5": h_tp=h_arma=h_vel=False; pts_banco=0
                    guardar(); menu()
            elif -100 <= x <= 100:
                cod = v.textinput("CÓDIGO", "Cupón:")
                if cod == "nesus211": pts_banco += 2000
                elif cod == "pro.test": pts_banco += 10000
                guardar(); menu()
            elif x > 100:
                mostrar_tienda()
                op = v.textinput("COMPRA", "Número (0 salir):")
                if op=="1" and pts_banco>=1000: pts_banco-=1000; h_tp=True
                elif op=="2" and pts_banco>=1500: pts_banco-=1500; h_arma=True
                elif op=="3" and pts_banco>=1500: pts_banco-=1500; h_vel=True
                elif op=="4" and pts_banco>=500: pts_banco-=500; vidas+=1
                guardar(); menu()
            return
        if -150 < y < 100: iniciar(); return

    if vivo:
        if y > 200 and h_tp and time.time() > cd_tp:
            p.setx(random.randint(-250, 250)); cd_tp = time.time() + 5; dibujar_jugador()
        elif x < -100: 
            vel = 75 if h_vel else 45
            p.setx(max(-270, p.xcor() - vel)); dibujar_jugador()
        elif x > 100: 
            vel = 75 if h_vel else 45
            p.setx(min(270, p.xcor() + vel)); dibujar_jugador()
        else:
            if h_arma or super_laser:
                d = turtle.Turtle(); d.shape("square"); d.color("magenta" if super_laser else "cyan")
                d.shapesize(0.2 if not super_laser else 0.8); d.penup()
                d.goto(p.xcor(), p.ycor()+40); tiros_jugador.append(d)

# --- BUCLE DE JUEGO ---
def actualizar():
    global pts_partida, pts_banco, vivo, vidas, jefe_activo, vida_jefe
    if vivo:
        t.clear()
        txt(f"PTS: {pts_partida} | VIDAS: {vidas} | BANCO: ${pts_banco}", 0, 360, 10, "white")
        
        if pts_partida >= 300 and not jefe_activo:
            jefe_activo = turtle.Turtle(); jefe_activo.shape("square"); jefe_activo.color("#800000")
            jefe_activo.shapesize(7); jefe_activo.penup(); jefe_activo.goto(0, 350)
            jefe_activo.dx = 8; vida_jefe = 150

        if random.randint(1, 12) == 1:
            b = turtle.Turtle(); b.shape("circle"); b.color("#ff3333"); b.penup()
            b.goto(random.randint(-280, 280), 400); balas_enemigas.append(b)

        for b in balas_enemigas[:]:
            b.sety(b.ycor() - 18)
            if b.distance(p) < 40:
                if not inmortal: vidas -= 1
                b.hideturtle(); balas_enemigas.remove(b)
                if vidas <= 0: 
                    pts_banco += pts_partida; guardar(); vivo = False
                    txt("TORRETA DESTRUIDA", 0, 0, 25, "red"); v.ontimer(menu, 2000); return
            if b.ycor() < -400:
                b.hideturtle(); balas_enemigas.remove(b); pts_partida += 2

        for d in tiros_jugador[:]:
            d.sety(d.ycor() + 30)
            if jefe_activo and d.distance(jefe_activo) < 70:
                vida_jefe -= 5; d.hideturtle(); tiros_jugador.remove(d)
                if vida_jefe <= 0:
                    jefe_activo.hideturtle(); jefe_activo = None
                    pts_partida += 1000; pts_banco += 5000; guardar()
            elif d.ycor() > 400: d.hideturtle(); tiros_jugador.remove(d)

        if jefe_activo:
            jefe_activo.setx(jefe_activo.xcor() + jefe_activo.dx)
            if jefe_activo.xcor() > 230 or jefe_activo.xcor() < -230: jefe_activo.dx *= -1
            txt(f"BOSS HP: {vida_jefe}%", 0, 310, 10, "red")

        v.update()
        v.ontimer(actualizar, 20)

v.onclick(tocar)
menu()
v.mainloop()
