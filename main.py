# -*- coding: utf-8 -*-

import pgzrun
from pgzero.builtins import Actor, Rect
from random import randint
import os

# ----- CONFIGURAÇÃO DA TELA -----
WIDTH = 1000
HEIGHT = 700
GROUND_Y = 500
GRAVITY = 0.5

# ----- ESTADO DO JOGO -----
game_state = "menu"
sound_on = True

# ----- VIDAS -----
max_lives = 3
lives = max_lives

# ----- SPRITES -----
hero_images_idle = ["hero_idle_1", "hero_idle_2"]
hero_images_run = ["hero_run_1", "hero_run_2"]
enemy_images_idle = ["enemy_idle_1", "enemy_idle_2"]

# ----- CLASSES -----
class Hero:
    def __init__(self):
        self.actor = Actor("hero_idle_1", (100, GROUND_Y))
        self.vx = 0
        self.vy = 0
        self.on_ground = True
        self.frame = 0
        self.direction = "right"

    def move(self):
        self.actor.x += self.vx
        self.actor.y += self.vy

        if self.actor.x < 0:
            self.actor.x = 0
        if self.actor.x > WIDTH:
            self.actor.x = WIDTH

        if self.vx != 0:
            self.frame += 0.1
            idx = int(self.frame) % len(hero_images_run)
            self.actor.image = hero_images_run[idx]
        else:
            self.frame += 0.05
            idx = int(self.frame) % len(hero_images_idle)
            self.actor.image = hero_images_idle[idx]

class Enemy:
    def __init__(self, x, y, territory):
        self.actor = Actor("enemy_idle_1", (x, y))
        self.territory = territory
        self.vx = 2
        self.frame = 0

    def move(self):
        self.actor.x += self.vx
        if self.actor.x > self.territory[1] or self.actor.x < self.territory[0]:
            self.vx *= -1
        self.frame += 0.1
        idx = int(self.frame) % len(enemy_images_idle)
        self.actor.image = enemy_images_idle[idx]

# ----- FUNÇÃO DE RESET -----
def reset_game():
    global hero, enemies, lives
    lives = max_lives
    hero.actor.pos = (100, GROUND_Y)
    hero.vx = 0
    hero.vy = 0
    hero.on_ground = True
    hero.frame = 0
    hero.direction = "right"

    enemies[:] = [
        Enemy(400, GROUND_Y, (300, 500)),
        Enemy(700, GROUND_Y, (650, 900))
    ]

# ----- PERSONAGENS -----
hero = Hero()
enemies = [
    Enemy(400, GROUND_Y, (300, 500)),
    Enemy(700, GROUND_Y, (650, 900))
]

# ----- NUVENS -----
clouds = [Actor("cloud", (randint(0, WIDTH), randint(50, 200))) for _ in range(5)]

# ----- BOTÕES -----
menu_buttons = {
    "Iniciar": Rect((450, 300), (100, 50)),
    "Som": Rect((450, 380), (100, 50)),
    "Sair": Rect((450, 460), (100, 50))
}

# ----- MÚSICA -----
def play_music(name):
    if sound_on:
        try:
            music.play(name)  # Sem extensão
        except KeyError:
            print(f"Warning: music '{name}' not found!")

# ----- FUNÇÃO PARA DESENHAR BOTÕES -----
def draw_buttons(buttons):
    for text, rect in buttons.items():
        screen.draw.filled_rect(rect, "lightgray")
        if text == "Som" and not sound_on:
            screen.draw.text("X", center=(rect.centerx, rect.centery), color="red", fontsize=40)
        else:
            screen.draw.text(text, center=rect.center, color="black")

# ----- DESENHO -----
def draw():
    screen.clear()
    if game_state == "menu":
        draw_menu()
    elif game_state == "playing":
        draw_game()
    elif game_state == "game_over":
        draw_game_over()
    elif game_state == "victory":
        draw_victory()

def draw_menu():
    screen.fill("darkblue")
    screen.draw.text("MEU JOGO", center=(WIDTH/2, 150), fontsize=50, color="white")
    draw_buttons(menu_buttons)

def draw_game():
    screen.fill("skyblue")
    for cloud in clouds:
        cloud.draw()
    screen.draw.filled_rect(Rect((0, GROUND_Y+30), (WIDTH, HEIGHT-GROUND_Y)), "green")
    for i in range(max_lives):
        if i < lives:
            screen.blit("heart_full", (20 + i*40, 20))
        else:
            screen.blit("heart_empty", (20 + i*40, 20))
    hero.actor.draw()
    for enemy in enemies:
        enemy.actor.draw()

def draw_game_over():
    screen.fill("black")
    screen.draw.text("Tente Novamente", center=(WIDTH/2, HEIGHT/2 - 100), fontsize=80, color="red")
    buttons = {
        "Iniciar": Rect((WIDTH/2 - 50, HEIGHT/2 + 20), (100, 50)),
        "Sair": Rect((WIDTH/2 - 50, HEIGHT/2 + 90), (100, 50))
    }
    draw_buttons(buttons)

def draw_victory():
    screen.fill("purple")
    screen.draw.text("Boa Demais!!", center=(WIDTH/2, HEIGHT/2 - 100), fontsize=80, color="yellow")
    buttons = {
        "Iniciar": Rect((WIDTH/2 - 50, HEIGHT/2 + 20), (100, 50)),
        "Sair": Rect((WIDTH/2 - 50, HEIGHT/2 + 90), (100, 50))
    }
    draw_buttons(buttons)

# ----- UPDATE -----
def update():
    global game_state, lives
    for cloud in clouds:
        cloud.x += 0.3
        if cloud.x > WIDTH + 50:
            cloud.x = -50

    if game_state == "playing":
        hero.vy += GRAVITY
        hero.move()

        hero.on_ground = False
        if hero.actor.y >= GROUND_Y:
            hero.actor.y = GROUND_Y
            hero.vy = 0
            hero.on_ground = True

        for enemy in enemies:
            enemy.move()
            if hero.actor.colliderect(enemy.actor):
                try:
                    sounds.hit.play()
                except Exception:
                    pass
                lives -= 1
                if lives > 0:
                    hero.actor.pos = (100, GROUND_Y)
                    hero.vx = 0
                    hero.vy = 0
                    hero.on_ground = True
                else:
                    game_state = "game_over"

        if hero.actor.x >= WIDTH:
            game_state = "victory"

# ----- INPUT TECLADO -----
def on_key_down(key):
    if game_state == "playing":
        if key == keys.RIGHT:
            hero.vx = 5
            hero.direction = "right"
        elif key == keys.LEFT:
            hero.vx = -5
            hero.direction = "left"
        elif key == keys.SPACE and hero.on_ground:
            hero.vy = -10
            hero.on_ground = False
            try:
                if sound_on:
                    sounds.jump.play()
            except Exception:
                pass

def on_key_up(key):
    if key in [keys.RIGHT, keys.LEFT]:
        hero.vx = 0

# ----- MENU CLICK -----
def on_mouse_down(pos):
    global game_state, sound_on
    if game_state == "menu":
        if menu_buttons["Iniciar"].collidepoint(pos):
            reset_game()
            game_state = "playing"
            play_music("bg_music")
        elif menu_buttons["Som"].collidepoint(pos):
            sound_on = not sound_on
            if sound_on:
                play_music("bg_music")
            else:
                music.stop()
        elif menu_buttons["Sair"].collidepoint(pos):
            exit()
    elif game_state in ["game_over", "victory"]:
        buttons = {
            "Iniciar": Rect((WIDTH/2 - 50, HEIGHT/2 + 20), (100, 50)),
            "Sair": Rect((WIDTH/2 - 50, HEIGHT/2 + 90), (100, 50))
        }
        if buttons["Iniciar"].collidepoint(pos):
            reset_game()
            game_state = "playing"
            play_music("bg_music")
        elif buttons["Sair"].collidepoint(pos):
            exit()

# ----- EXECUÇÃO -----
play_music("bg_music")  # Começa tocando desde o início
pgzrun.go()
