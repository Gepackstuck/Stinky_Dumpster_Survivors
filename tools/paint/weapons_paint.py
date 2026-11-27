"""Оружие в руках (32x32, рабочий конец вправо) и снаряды в Paint-стиле. Снаряд каждого оружия повторяет его форму и цвет."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
from chars import B, Ln, Pl, R
from sprites import (BLACK, BLUE, BROWN, CYAN, DGREEN, DGREY, DPINK, DPURPLE, GREEN, GREY, PINK, PURPLE, RED, SKIN, WHITE, YELLOW, finish, new_img, new_mask, paint, px, shade, union)

ORANGE = (255, 122, 0)
DORANGE = (150, 60, 0)
DBROWN = (70, 38, 16)
TAN = (200, 120, 50)
STEEL = (140, 150, 175)
DSTEEL = (70, 78, 100)
CREAM = (240, 226, 190)
S = 40


def _done(img, *masks):
    return finish(img, union(*masks))





def condensed_milk():
    img = new_img(S, S)
    can = R(S, S, 7, 8, 24, 25)
    top = B(S, S, 15, 8, 9, 3, 8, 0.3, 12)
    drip = Pl(S, S, [(22, 25), (26, 25), (24, 30)])
    sil = union(can, top, drip)
    paint(img, drip, CREAM)
    paint(img, can, BLUE)
    shade(img, can, (12, 12, 150), "checker", 1.0)
    paint(img, R(S, S, 7, 13, 24, 20), WHITE)
    paint(img, B(S, S, 15, 16, 3, 2, 9, 0.3, 8), RED)
    paint(img, top, GREY)
    paint(img, Ln(S, S, [(18, 8), (28, 2)], 1), CREAM)
    return _done(img, sil, Ln(S, S, [(18, 8), (28, 2)], 1))


def pipe_gun():
    img = new_img(S, S)
    barrel = R(S, S, 12, 10, 30, 15)
    grip = Pl(S, S, [(6, 12), (14, 12), (12, 26), (5, 26)])
    tape = R(S, S, 12, 15, 20, 17)
    sil = union(barrel, grip, tape)
    paint(img, grip, BROWN)
    paint(img, barrel, STEEL)
    shade(img, barrel, DSTEEL, "checker", 1.0)
    paint(img, R(S, S, 28, 11, 30, 14), BLACK)
    paint(img, tape, CYAN)
    paint(img, R(S, S, 18, 9, 21, 10), DSTEEL)
    return _done(img, sil)



def frying_pan():
    img = new_img(S, S)
    handle = R(S, S, 2, 14, 14, 18)
    pan = B(S, S, 21, 16, 10, 10, 10, 0.5, 16)
    paint(img, handle, BROWN)
    paint(img, pan, DGREY)
    shade(img, pan, BLACK, "checker", 1.0)
    paint(img, B(S, S, 21, 16, 7, 7, 11, 0.5, 14), GREY)
    paint(img, B(S, S, 19, 14, 2, 2, 12, 0.2, 8), WHITE)
    paint(img, B(S, S, 23, 18, 2, 2, 13, 0.2, 8), BROWN)
    return _done(img, handle, pan)


def rolling_pin():
    img = new_img(S, S)
    roll = R(S, S, 8, 11, 24, 21)
    h1 = R(S, S, 2, 14, 8, 18)
    h2 = R(S, S, 24, 14, 30, 18)
    sil = union(roll, h1, h2)
    paint(img, sil, TAN)
    shade(img, roll, BROWN, "checker", 1.0)
    paint(img, R(S, S, 11, 12, 21, 13), CREAM)
    paint(img, B(S, S, 16, 16, 2, 2, 14, 0.3, 8), RED)
    return _done(img, sil)


def rotten_cheese():
    img = new_img(S, S)
    wedge = Pl(S, S, [(3, 22), (27, 8), (29, 20), (28, 26), (4, 26)])
    paint(img, wedge, YELLOW)
    shade(img, wedge, ORANGE, "checker", 1.0)
    for (x, y, r) in ((10, 20, 2), (18, 17, 2), (23, 22, 2), (14, 24, 1)):
        paint(img, B(S, S, x, y, r, r, x, 0.3, 8), DBROWN)
    paint(img, B(S, S, 8, 24, 3, 2, 15, 0.5, 8), GREEN)
    paint(img, B(S, S, 25, 14, 3, 2, 16, 0.5, 8), GREEN)
    paint(img, Ln(S, S, [(14, 8), (15, 3)], 1), GREEN)
    return _done(img, wedge, Ln(S, S, [(14, 8), (15, 3)], 1))



def bottle():
    img = new_img(S, S)
    body = R(S, S, 3, 10, 18, 22)
    neck = Pl(S, S, [(18, 12), (28, 14), (28, 18), (18, 20)])
    sil = union(body, neck)
    paint(img, sil, GREEN)
    shade(img, sil, DGREEN, "checker", 1.0)
    paint(img, R(S, S, 7, 13, 14, 19), CREAM)
    paint(img, R(S, S, 9, 15, 12, 16), RED)
    paint(img, R(S, S, 27, 14, 29, 18), YELLOW)
    paint(img, Ln(S, S, [(5, 11), (15, 11)], 1), WHITE)
    return _done(img, sil)



def plunger():
    img = new_img(S, S)
    stick = R(S, S, 2, 15, 20, 18)
    cup = Pl(S, S, [(20, 8), (30, 4), (30, 28), (20, 24)])
    sil = union(stick, cup)
    paint(img, stick, BROWN)
    paint(img, cup, RED)
    shade(img, cup, (130, 0, 30), "checker", 1.0)
    paint(img, Ln(S, S, [(22, 12), (22, 20)], 1), (255, 120, 140))
    paint(img, B(S, S, 27, 16, 2, 2, 19, 0.3, 8), BROWN)
    return _done(img, sil)






def lighter():
    img = new_img(S, S)
    body = R(S, S, 3, 11, 20, 25)
    top = R(S, S, 20, 13, 27, 23)
    wheel = B(S, S, 23, 12, 3, 3, 41, 0.2, 8)
    flame = Pl(S, S, [(27, 18), (28, 11), (31, 14), (32, 6), (35, 15), (37, 12), (37, 20), (34, 25), (28, 24)])
    sil = union(body, top, wheel, flame)
    paint(img, flame, ORANGE)
    paint(img, Pl(S, S, [(29, 18), (31, 12), (33, 16), (35, 17), (34, 22), (30, 22)]), YELLOW)
    paint(img, Pl(S, S, [(30, 19), (33, 18), (33, 21), (30, 21)]), WHITE)
    paint(img, body, RED)
    shade(img, body, (130, 0, 30), "checker", 1.0)
    paint(img, R(S, S, 5, 14, 16, 22), (255, 120, 140))
    paint(img, R(S, S, 5, 17, 16, 22), YELLOW)
    paint(img, top, GREY)
    paint(img, R(S, S, 20, 13, 27, 14), WHITE)
    paint(img, wheel, DGREY)
    px(img, 23, 12, YELLOW)
    return _done(img, sil)


def sock():
    img = new_img(S, S)
    leg = R(S, S, 6, 4, 16, 20)
    foot = Pl(S, S, [(6, 20), (16, 20), (29, 20), (30, 25), (26, 29), (6, 29)])
    heel = B(S, S, 8, 26, 4, 4, 42, 0.4, 8)
    sil = union(leg, foot, heel)
    paint(img, sil, WHITE)
    shade(img, sil, GREY, "checker", 1.0)
    paint(img, R(S, S, 6, 4, 16, 7), RED)
    paint(img, R(S, S, 6, 8, 16, 9), RED)
    paint(img, B(S, S, 14, 24, 4, 3, 43, 0.5, 8), BROWN)
    toe = B(S, S, 28, 26, 3, 3, 44, 0.3, 8)
    paint(img, toe, SKIN)
    paint(img, Ln(S, S, [(28, 25), (28, 27)], 1), DBROWN)
    for x in (9, 12, 15):
        paint(img, Ln(S, S, [(x, 3), (x + 2, 0), (x, -2)], 1), GREEN)
    paint(img, Ln(S, S, [(20, 17), (22, 14), (20, 11), (22, 8)], 1), GREEN)
    return _done(img, sil, Ln(S, S, [(20, 17), (22, 14), (20, 11), (22, 8)], 1))



def blowtorch():
    img = new_img(S, S)
    tank = R(S, S, 2, 10, 14, 26)
    cap = R(S, S, 5, 7, 11, 10)
    pipe = R(S, S, 14, 15, 24, 19)
    grip = R(S, S, 15, 19, 19, 27)
    nozzle = Pl(S, S, [(24, 13), (28, 12), (28, 22), (24, 21)])
    flame = Pl(S, S, [(28, 14), (36, 12), (39, 17), (36, 22), (28, 20)])
    sil = union(tank, cap, pipe, grip, nozzle, flame)
    paint(img, flame, (60, 140, 255))
    paint(img, Pl(S, S, [(29, 15), (35, 14), (37, 17), (35, 20), (29, 19)]), YELLOW)
    paint(img, Pl(S, S, [(30, 16), (34, 16), (35, 17), (34, 18), (30, 18)]), WHITE)
    paint(img, tank, ORANGE)
    shade(img, tank, DORANGE, "checker", 1.0)
    paint(img, R(S, S, 4, 14, 12, 20), WHITE)
    paint(img, B(S, S, 8, 17, 2, 2, 57, 0.2, 8), RED)
    paint(img, cap, GREY)
    paint(img, pipe, DGREY)
    paint(img, grip, BROWN)
    paint(img, nozzle, STEEL)
    return _done(img, sil)


def tin_bomb():
    img = new_img(S, S)
    can = R(S, S, 5, 12, 24, 28)
    top = B(S, S, 14, 12, 10, 3, 58, 0.3, 12)
    fuse = Ln(S, S, [(14, 10), (16, 5), (21, 3), (24, 5)], 1)
    sil = union(can, top, fuse)
    paint(img, can, STEEL)
    shade(img, can, DSTEEL, "checker", 1.0)
    paint(img, R(S, S, 5, 16, 24, 24), RED)
    paint(img, B(S, S, 14, 19, 3, 3, 59, 0.2, 8), WHITE)
    paint(img, R(S, S, 12, 21, 16, 23), WHITE)
    px(img, 13, 19, BLACK)
    px(img, 15, 19, BLACK)
    paint(img, top, GREY)
    paint(img, fuse, BROWN)
    spark = Pl(S, S, [(24, 5), (26, 1), (27, 5), (31, 4), (28, 7), (30, 11), (26, 8), (23, 10)])
    paint(img, spark, YELLOW)
    return _done(img, sil, spark)


def extension_cord():
    img = new_img(S, S)
    coil = union(B(S, S, 9, 18, 8, 8, 60, 0.3, 14), B(S, S, 13, 21, 7, 6, 61, 0.3, 12))
    cable = Ln(S, S, [(14, 14), (20, 12), (22, 17)], 2)
    plug = R(S, S, 21, 15, 27, 23)
    prongs = union(R(S, S, 27, 16, 30, 17), R(S, S, 27, 21, 30, 22))
    bolt = Pl(S, S, [(31, 8), (36, 8), (33, 14), (38, 14), (30, 26), (32, 17), (28, 17)])
    sil = union(coil, cable, plug, prongs, bolt)
    paint(img, bolt, YELLOW)
    paint(img, coil, ORANGE)
    shade(img, coil, DORANGE, "checker", 1.0)
    paint(img, B(S, S, 9, 18, 4, 4, 62, 0.3, 10), DORANGE)
    paint(img, B(S, S, 9, 18, 1.5, 1.5, 63, 0.3, 8), BLACK)
    paint(img, cable, ORANGE)
    paint(img, plug, WHITE)
    shade(img, plug, GREY, "checker", 1.0)
    paint(img, prongs, STEEL)
    return _done(img, sil)


def mosin():
    img = new_img(S, S)
    stock = Pl(S, S, [(0, 18), (12, 16), (20, 17), (20, 21), (12, 22), (0, 25)])
    barrel = R(S, S, 20, 17, 33, 19)
    bolt = union(Ln(S, S, [(14, 16), (12, 10)], 2), B(S, S, 12, 10, 2, 2, 64, 0.2, 8))
    bayo = Pl(S, S, [(33, 17), (39, 18), (33, 19)])
    sling = Ln(S, S, [(3, 25), (14, 27), (22, 22)], 1)
    sil = union(stock, barrel, bolt, bayo, sling)
    paint(img, stock, BROWN)
    shade(img, stock, DBROWN, "checker", 1.0)
    paint(img, R(S, S, 20, 16, 24, 18), TAN)
    paint(img, barrel, STEEL)
    shade(img, barrel, DSTEEL, "checker", 1.0)
    paint(img, R(S, S, 24, 20, 33, 21), BROWN)
    paint(img, bolt, GREY)
    paint(img, bayo, WHITE)
    paint(img, sling, RED)
    paint(img, R(S, S, 0, 19, 2, 24), YELLOW)
    return _done(img, sil)


def spray_can():
    img = new_img(S, S)
    can = R(S, S, 3, 8, 20, 26)
    shoulder = Pl(S, S, [(20, 11), (24, 13), (24, 21), (20, 23)])
    nozzle = R(S, S, 24, 14, 28, 20)
    trigger = R(S, S, 25, 11, 28, 14)
    sil = union(can, shoulder, nozzle, trigger)
    paint(img, can, PINK)
    shade(img, can, DPINK, "checker", 1.0)
    paint(img, R(S, S, 5, 12, 18, 22), WHITE)
    paint(img, Pl(S, S, [(9, 14), (14, 14), (13, 18), (10, 18)]), RED)
    paint(img, R(S, S, 5, 9, 18, 10), CYAN)
    paint(img, shoulder, GREY)
    paint(img, nozzle, DGREY)
    paint(img, trigger, RED)
    for (x, y) in ((30, 15), (33, 13), (33, 18), (36, 16), (31, 20), (35, 21)):
        paint(img, B(S, S, x, y, 1.3, 1.3, x, 0.2, 8), PINK)
    return _done(img, sil)



def slipper():
    img = new_img(S, S)
    sole = Pl(S, S, [(1, 25), (4, 29), (30, 29), (36, 25), (34, 22), (3, 22)])
    toe = B(S, S, 26, 17, 11, 8, 47, 0.4, 14)
    back = B(S, S, 8, 19, 7, 6, 48, 0.4, 12)
    sil = union(sole, toe, back)
    paint(img, sole, BLUE)
    shade(img, sole, (12, 12, 150), "checker", 1.0)
    paint(img, toe, PINK)
    paint(img, back, PINK)
    for k in range(4):
        paint(img, R(S, S, 19 + k * 5, 10, 20 + k * 5, 24), WHITE)
    for k in range(3):
        paint(img, R(S, S, 14, 12 + k * 4, 36, 13 + k * 4), WHITE)
    paint(img, B(S, S, 13, 17, 4, 3, 49, 0.3, 8), BLACK)
    paint(img, B(S, S, 34, 21, 2, 2, 50, 0.2, 8), BROWN)
    return _done(img, sil)



def laser_pointer():
    img = new_img(S, S)
    body = R(S, S, 1, 12, 26, 22)
    tip = R(S, S, 26, 14, 30, 20)
    clip = R(S, S, 4, 9, 16, 12)
    sil = union(body, tip, clip)
    paint(img, body, GREY)
    shade(img, body, DGREY, "checker", 1.0)
    paint(img, R(S, S, 8, 12, 17, 22), DGREY)
    paint(img, R(S, S, 19, 14, 22, 17), RED)
    paint(img, R(S, S, 2, 14, 6, 15), WHITE)
    paint(img, tip, DSTEEL)
    paint(img, clip, STEEL)
    beam = new_mask(S, S)
    for x in range(31, 38):
        beam = union(beam, R(S, S, x, 16, x, 17))
    paint(img, beam, RED)
    dot = B(S, S, 38, 16, 2, 2, 71, 0.2, 8)
    paint(img, dot, (255, 120, 120))
    px(img, 38, 16, WHITE)
    return _done(img, sil, dot)


def slingshot():
    img = new_img(S, S)
    stem = Ln(S, S, [(3, 31), (17, 21)], 6)
    p1 = Ln(S, S, [(17, 21), (30, 6)], 5)
    p2 = Ln(S, S, [(17, 21), (32, 32)], 5)
    band = Ln(S, S, [(30, 6), (24, 20), (32, 32)], 2)
    sil = union(stem, p1, p2, band)
    paint(img, union(stem, p1, p2), BROWN)
    shade(img, union(stem, p1, p2), DBROWN, "checker", 1.0)
    paint(img, Ln(S, S, [(3, 31), (11, 26)], 6), CYAN)
    paint(img, band, PINK)
    paint(img, B(S, S, 24, 20, 3, 3, 72, 0.3, 8), GREY)
    px(img, 24, 19, WHITE)
    return _done(img, sil)


def mop():
    img = new_img(S, S)
    stick = Ln(S, S, [(1, 7), (21, 14)], 4)
    band = Pl(S, S, [(19, 8), (26, 7), (28, 22), (21, 24)])
    strands = new_mask(S, S)
    for k, y in enumerate(range(10, 25, 2)):
        strands = union(strands, Ln(S, S, [(26 + (k % 2), y), (35 + (k % 3) * 2, y + 4 + (k % 2) * 5)], 3))
    sil = union(stick, band, strands)
    paint(img, strands, WHITE)
    shade(img, strands, GREY, "checker", 1.0)
    paint(img, stick, BROWN)
    paint(img, band, CYAN)
    paint(img, Ln(S, S, [(23, 9), (25, 22)], 2), BLUE)
    for (x, y) in ((32, 22), (35, 18), (31, 16)):
        paint(img, B(S, S, x, y, 1.8, 1.8, x + y, 0.2, 8), BROWN)
    return _done(img, sil)


def shiv():
    img = new_img(S, S)
    blade = Pl(S, S, [(12, 10), (28, 8), (39, 18), (28, 24), (12, 22)])
    handle = R(S, S, 1, 11, 12, 21)
    sil = union(blade, handle)
    paint(img, blade, STEEL)
    shade(img, blade, DSTEEL, "checker", 1.0)
    paint(img, Ln(S, S, [(14, 14), (32, 14), (37, 18)], 1), WHITE)
    paint(img, R(S, S, 11, 9, 14, 23), DGREY)
    paint(img, handle, CREAM)
    for x in (2, 5, 8):
        paint(img, Ln(S, S, [(x, 11), (x + 3, 21)], 2), (180, 150, 110))
    for (x, y) in ((22, 19), (30, 19), (17, 20)):
        paint(img, B(S, S, x, y, 2, 2, x, 0.2, 8), RED)
    paint(img, Ln(S, S, [(22, 21), (22, 26)], 1), RED)
    paint(img, Ln(S, S, [(30, 21), (30, 25)], 1), RED)
    return _done(img, sil, Ln(S, S, [(22, 21), (22, 26)], 1))



def syringe():
    img = new_img(S, S)
    barrel = R(S, S, 7, 10, 28, 22)
    plunger_ = R(S, S, 1, 14, 8, 18)
    thumb = R(S, S, 0, 10, 3, 22)
    flange = R(S, S, 25, 8, 28, 24)
    needle = Ln(S, S, [(29, 16), (39, 16)], 2)
    sil = union(barrel, plunger_, thumb, flange, needle)
    paint(img, thumb, GREY)
    paint(img, plunger_, GREY)
    paint(img, barrel, WHITE)
    shade(img, barrel, GREY, "checker", 1.0)
    paint(img, R(S, S, 9, 13, 24, 19), GREEN)
    for x in (11, 14, 17, 20):
        paint(img, R(S, S, x, 10, x, 12), BLACK)
    paint(img, flange, DGREY)
    paint(img, needle, STEEL)
    paint(img, B(S, S, 39, 18, 1.5, 2.5, 73, 0.2, 8), GREEN)
    return _done(img, sil)


def crossbow():
    img = new_img(S, S)
    stock = R(S, S, 0, 17, 28, 23)
    grip = R(S, S, 6, 23, 12, 30)
    limbs = Ln(S, S, [(24, 2), (31, 20), (24, 38)], 4)
    string = Ln(S, S, [(24, 2), (14, 20), (24, 38)], 1)
    bolt = Ln(S, S, [(12, 20), (37, 20)], 2)
    head = Pl(S, S, [(35, 15), (39, 20), (35, 25)])
    sil = union(stock, grip, limbs, string, bolt, head)
    paint(img, stock, BROWN)
    shade(img, stock, DBROWN, "checker", 1.0)
    paint(img, grip, DBROWN)
    paint(img, limbs, DBROWN)
    paint(img, string, WHITE)
    paint(img, bolt, GREY)
    paint(img, head, STEEL)
    paint(img, R(S, S, 12, 18, 16, 19), RED)
    return _done(img, sil)


def shovel():
    img = new_img(S, S)
    shaft = Ln(S, S, [(4, 20), (19, 17)], 4)
    grip = union(R(S, S, 0, 10, 4, 25), R(S, S, 0, 10, 8, 13))
    collar = Pl(S, S, [(17, 14), (23, 11), (23, 24), (17, 20)])
    blade = Pl(S, S, [(23, 9), (29, 6), (36, 12), (39, 17), (36, 22), (29, 28), (23, 25)])
    foot = R(S, S, 22, 24, 30, 27)
    sil = union(shaft, grip, collar, blade, foot)
    paint(img, shaft, TAN)
    paint(img, grip, BROWN)
    paint(img, collar, DSTEEL)
    paint(img, blade, (200, 210, 230))
    shade(img, blade, STEEL, "checker", 1.1)
    paint(img, Ln(S, S, [(25, 10), (25, 24)], 1), WHITE)
    paint(img, Ln(S, S, [(28, 8), (36, 13), (38, 17)], 1), WHITE)
    paint(img, Pl(S, S, [(33, 14), (38, 17), (33, 20)]), (120, 70, 30))
    for (x, y) in ((34, 17), (31, 20)):
        paint(img, B(S, S, x, y, 2, 2, x * y, 0.3, 8), BROWN)
    paint(img, foot, DSTEEL)
    return _done(img, sil)


def centered(fn):
    def wrap():
        im = fn()
        bb = im.getchannel("A").getbbox()
        out = new_img(S, S)
        if bb:
            c = im.crop(bb)
            out.alpha_composite(c, ((S - c.width) // 2, (S - c.height) // 2))
        return out
    return wrap


HELD0 = {
    "lighter": lighter, "sock": sock, "slingshot": slingshot, "laser_pointer": laser_pointer, "mop": mop, "slipper": slipper, "condensed_milk": condensed_milk,
    "pipe_gun": pipe_gun, "crossbow": crossbow, "frying_pan": frying_pan, "rolling_pin": rolling_pin, "rotten_cheese": rotten_cheese, "spray_can": spray_can,
    "bottle": bottle, "mosin": mosin, "plunger": plunger, "shiv": shiv, "shovel": shovel, "blowtorch": blowtorch, "syringe": syringe, "tin_bomb": tin_bomb,
    "extension_cord": extension_cord,
}


HELD = {k: centered(v) for k, v in HELD0.items()}


# ---------------------------------------------------------------- снаряды (смотрят вправо)
def p_spark():
    w, h = 12, 8
    img = new_img(w, h)
    m = Pl(w, h, [(1, 4), (6, 0), (11, 3), (11, 5), (6, 7)])
    paint(img, m, ORANGE)
    paint(img, Pl(w, h, [(4, 4), (7, 2), (10, 4), (7, 6)]), YELLOW)
    return finish(img, m)


def p_pellet():
    w, h = 6, 6
    img = new_img(w, h)
    m = B(w, h, 3, 3, 2, 2, 31, 0.2, 8)
    paint(img, m, YELLOW)
    px(img, 2, 2, WHITE)
    return finish(img, m)


def p_bolt():
    w, h = 24, 7
    img = new_img(w, h)
    shaft = R(w, h, 2, 3, 18, 3)
    head = Pl(w, h, [(18, 1), (23, 3), (18, 5)])
    fl = union(Pl(w, h, [(0, 1), (4, 3), (0, 3)]), Pl(w, h, [(0, 5), (4, 3), (0, 3)]))
    paint(img, shaft, BROWN)
    paint(img, head, STEEL)
    paint(img, fl, RED)
    return finish(img, union(shaft, head, fl))


def p_slug():
    w, h = 24, 7
    img = new_img(w, h)
    tail = Pl(w, h, [(0, 3), (8, 1), (8, 5)])
    body = R(w, h, 8, 1, 19, 5)
    nose = Pl(w, h, [(19, 1), (23, 3), (19, 5)])
    paint(img, tail, WHITE)
    paint(img, body, YELLOW)
    paint(img, nose, ORANGE)
    paint(img, R(w, h, 9, 2, 17, 2), WHITE)
    return finish(img, union(tail, body, nose))


def p_paint():
    w, h = 10, 10
    img = new_img(w, h)
    m = B(w, h, 5, 5, 3.5, 3.5, 32, 0.8, 10)
    paint(img, m, PINK)
    paint(img, B(w, h, 3, 3, 1.5, 1.5, 33, 0.3, 8), WHITE)
    px(img, 8, 6, DPINK)
    return finish(img, m)


def p_needle():
    w, h = 18, 6
    img = new_img(w, h)
    n = R(w, h, 5, 2, 17, 2)
    hub = R(w, h, 0, 0, 5, 4)
    paint(img, n, STEEL)
    paint(img, hub, WHITE)
    paint(img, R(w, h, 1, 1, 4, 3), GREEN)
    return finish(img, union(n, hub))


def p_flame():
    w, h = 16, 10
    img = new_img(w, h)
    m = Pl(w, h, [(0, 5), (5, 1), (12, 2), (15, 5), (12, 8), (5, 9)])
    paint(img, m, ORANGE)
    paint(img, Pl(w, h, [(3, 5), (7, 3), (12, 5), (7, 7)]), YELLOW)
    paint(img, Pl(w, h, [(6, 5), (9, 4), (11, 5), (9, 6)]), WHITE)
    return finish(img, m)


def p_bottle():
    w, h = 18, 10
    img = new_img(w, h)
    body = R(w, h, 2, 2, 11, 7)
    neck = Pl(w, h, [(11, 3), (16, 4), (16, 5), (11, 6)])
    paint(img, union(body, neck), GREEN)
    shade(img, body, DGREEN, "checker", 1.0)
    paint(img, R(w, h, 4, 3, 8, 6), CREAM)
    px(img, 3, 3, WHITE)
    return finish(img, union(body, neck))


def p_milk():
    w, h = 16, 10
    img = new_img(w, h)
    m = B(w, h, 8, 5, 6, 3.6, 34, 0.9, 12)
    tail = Pl(w, h, [(0, 5), (4, 2), (4, 8)])
    paint(img, union(m, tail), CREAM)
    shade(img, m, YELLOW, "checker", 1.0)
    px(img, 10, 3, WHITE)
    return finish(img, union(m, tail))


def p_tin_bomb():
    w, h = 20, 16
    img = new_img(w, h)
    can = R(w, h, 3, 4, 16, 13)
    fuse = Ln(w, h, [(9, 3), (12, 0), (16, 0)], 1)
    paint(img, can, STEEL)
    shade(img, can, DSTEEL, "checker", 1.0)
    paint(img, R(w, h, 3, 7, 16, 9), RED)
    paint(img, fuse, BROWN)
    px(img, 17, 0, YELLOW)
    return finish(img, union(can, fuse))


def p_stone():
    w = h = 9
    img = new_img(w, h)
    m = B(w, h, 4, 4, 3, 3, 35, 0.6, 9)
    paint(img, m, GREY)
    shade(img, m, DGREY, "checker", 0.9)
    px(img, 3, 3, WHITE)
    return finish(img, m)


def p_dung():
    w, h = 10, 9
    img = new_img(w, h)
    m = B(w, h, 5, 5, 3.5, 3, 36, 0.8, 9)
    paint(img, m, BROWN)
    shade(img, m, DBROWN, "checker", 1.0)
    px(img, 4, 3, TAN)
    px(img, 8, 1, BLACK)
    return finish(img, m)


def p_slipper():
    w, h = 22, 10
    img = new_img(w, h)
    sole = B(w, h, 11, 6, 9, 2.4, 37, 0.4, 12)
    top = B(w, h, 13, 4, 6, 3, 38, 0.4, 10)
    paint(img, sole, WHITE)
    paint(img, top, PINK)
    shade(img, top, DPINK, "checker", 1.0)
    return finish(img, union(sole, top))


PROJ = {"projectile": p_slug, "proj_spark": p_spark, "proj_pellet": p_pellet, "proj_bolt": p_bolt, "proj_slug": p_slug, "proj_paint": p_paint, "proj_poison": p_needle,
        "proj_flame": p_flame, "proj_bottle": p_bottle, "proj_milk": p_milk, "proj_tin_bomb": p_tin_bomb, "proj_stone": p_stone, "proj_dung": p_dung, "proj_slipper": p_slipper}
