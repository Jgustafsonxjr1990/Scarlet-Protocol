#!/usr/bin/python3
# SPDX-License-Identifier: LGPL-3.0-or-later
"""Original Prism launcher illustrations. No network, installed applications or input artwork."""
import argparse
from functools import lru_cache
from pathlib import Path
import sys

sys.dont_write_bytecode = True

import prism_art as prism
from prism_art import WHITE, ICE, INK, RED, PINK, path, line, dot, ring, move, glint

# Brushed titanium, anodized steel, ruby enamel and cut-glass highlights.
# Every ramp lives on the object itself, in a 64-unit drawing grid.
SKY = '#8fe3ff'
MINT = '#5effc6'
GOLD = '#ffc454'
VIOLET = '#b59cff'
ROSE = '#ff799b'
NAVY = '#150e1d'
ORANGE = '#ff7946'
GRAPE = '#38051d'

for key, colors in {
    'ice': ('#ffffff', '#eeeeff', '#94a1b6', '#d7e1ec', '#8491ac', '#d9ccda', '#646780'),
    'steel': ('#dbdce8', '#596173', '#ffffff', '#595a70', '#27253a', '#c0c1d7', '#666276'),
    'rubyglass': ('#fff5fc', '#ff134b', '#bd0028', '#640315', '#ff053f', '#970014', '#ff1447'),
    'garnet': ('#ff5c6e', '#b10230', '#52001a', '#83002c', '#ff1242', '#680621', '#ff1e53'),
    'claret': ('#fe9eaf', '#9b0028', '#30031a', '#160913', '#750523', '#230912', '#ba0631'),
    'copper': ('#fffdd7', '#fa8061', '#b41d1a', '#ff4221', '#ab0c21', '#85001e', '#ff2442'),
    'night': ('#8888a4', '#333446', '#22202e', '#100f1b', '#05050b', '#242033', '#380513'),
    'nickel': ('#fafbff', '#97a1b9', '#ffffff', '#464c63', '#141627', '#aea9c2', '#454157'),
    'ribbon': ('#ff0035', '#ff365c', '#fff0ec', '#ff1746', '#f00038', '#ffc8d9', '#ff0036'),
}.items():
    prism.RAMPS[key] = ((17, 10, 39, 53), list(zip((0, .16, .31, .49, .64, .82, 1), colors)))
prism.RAMPS['glass'] = ((24, 22, 30), [(0,'#ff4260'),(.22,'#cb0035'),(.46,'#720019'),(.76,'#30071a'),(1,INK)])
prism.RAMPS['sonar'] = ((29, 28, 21), [(0,'#ff1f4f'),(.14,'#8f092a'),(.58,'#3c031d'),(1,'#110717')])


def cut(x, y, w, h, radius=2):
    """A chamfered face with straight, subpixel-safe corner joins."""
    return (f'M{x+radius} {y}H{x+w-radius}L{x+w} {y+radius}V{y+h-radius}L{x+w-radius} {y+h}'
            f'H{x+radius}L{x} {y+h-radius}V{y+radius}Z')


def metal(d, color, small, edge=WHITE):
    rail = line(d, INK, 4.5 if small else 3.8)
    if not small:
        rail = translate(0, 1.33, line(d, INK, 3.8) + path(d,INK)) + rail
    return (rail + line(d, 'alloy', 3.2 if small else 2.9)
            + line(d, INK, 1.9) + path(d, color)
            + line(d, edge, 1.12 if small else .72, .91))


def vents(x, y, width, small, tilt=0):
    # The enamel cuts sit inside a dark milled recess.
    h = 3.85 if small else 3.25
    slot = cut(x-1.2, y-.67, width+2.4, h+1.34, 1.1)
    core = line(slot,'alloy',1.05) + path(slot,INK)
    core += prism.slits(x,y,width/20,h/10,small)
    return angle(tilt, x+width/2, y+h/2, core)


def rivet(x, y, small, r=.85):
    if small:
        return ''
    return (dot(x,y,r+.56,INK) + dot(x,y,r,'alloy') + line(f'M{x-.42} {y}h.84',INK,.45))


def lamp(x, y, color, r=1.6):
    return (dot(x,y,r+1.6,color,.14) + dot(x,y,r+.62,INK) + dot(x,y,r,color)
            + dot(x-.32*r,y-.32*r,.36*r,WHITE,.85))


def bevel(d, small, color='ribbon'):
    return (line(d, INK, 3.7 if small else 2.7) + line(d, color, 2.48 if small else 1.75)
            + ('' if small else line(d,'#ffa5b1',.42,.82)))


def linework(d, color, small, thick=2.4, thin=1.4):
    return line(d, color, thick if small else thin)


def trim(small, d, color=WHITE, width=.78, alpha=.74):
    return '' if small else line(d, color, width, alpha)


def translate(x, y, art):
    return move(f'translate({x} {y})', art)


def angle(degrees, x, y, art):
    return move(f'rotate({degrees} {x} {y})', art)


def dial(x, y, r, color, small, edge=ICE):
    art = (dot(x,y,r+2,INK) + dot(x,y,r+1,'alloy') + dot(x,y,r,INK)
           + dot(x,y,r-.9,color) + ring(r-.95,edge,1.2 if small else .68,x,y))
    if not small:
        art += ring(r+.35,'nickel',.71,x,y) + ring(r-2.26,'ribbon',1.13,x,y)
    return art


def ticks(cx, cy, radius, count, color):
    return ''.join(angle(i*360/count, cx, cy,
                         line(f'M{cx} {cy-radius}v{2.5 if i % 3 == 0 else 1.1}', color, 1.12))
                   for i in range(count))


def chrome(small, x, y, scale=1):
    return '' if small else glint(x, y, scale)


def nimbus(small):
    # A rigid, chrome-rimmed cloud plate with illuminated blade vents.
    d = 'M37 51L34 48V44.7L37 41.8H39.5L42 38H47.5L50 40.6V43H51.7L54 45.2V48.7L51.6 51Z'
    art = (metal(d,'claret',small,ICE)
           + path('M35 46L42 44L46 38.6H42L39.8 42.7H37.3Z', WHITE,.33)
           + prism.slits(37.7,44.6,.638,.457,small))
    if not small:
        art += (line('M42.2 39.3H46.8L48.9 41.2', SKY, .97)
                + line('M37.4 50H51.2',PINK,.5) + glint(41.6,39.2,.47))
    return art


def portal(small):
    shell = 'M15 41L11 37V29L16 23H21L25 16H36L42 22L43 25H48L53 30V37L48 41Z'
    return (metal(shell, 'rubyglass', small) + path('M12 33L25 25L32 17H25.7L22 24H17L12 30Z', WHITE,.48)
            + path('M16 40L28 34L41 26H48L52 30L41 31L29 40Z', PINK,.51)
            + line('M25 37L32 30L39 37M32 30V49',INK,6.3)
            + linework('M25 37L32 30L39 37M32 30V49', WHITE, small, 4.5,3.1)
            + trim(small, 'M17 38H21M24 20L26 17.5H35L40 22.6') + chrome(small,24,19))


def envelope(small, face='rubyglass', interior='ice'):
    flap = 'M11 25L28 12H35L52 25V45L49 48H14L11 45Z'
    card = cut(17, 12, 28, 26)
    art = (metal(flap, NAVY, small, SKY) + metal(card, interior, small)
           + linework('M21 18H37M21 23H41M21 28H34', NAVY, small,2.8,1.75)
           + path('M11 25L31.5 38L52 25V45L49 48H14L11 45Z',face)
           + path('M12 26L30 38L13 46Z', WHITE,.26)
           + path('M51 26L34 38L50 45Z', NAVY,.21)
           + linework('M11 25L31.5 38L52 25',WHITE,small,2.13,1.36)
           + path('M13 46L26.5 34.5L31.5 38L36.5 34.5L50 46L48.5 48H15Z',face)
           + linework('M13 46L26 35M37 35L50 46',ICE,small,1.5,.86))
    return (art + trim(small,'M12.3 26.7V44M18 46.5H34M19 13.5H43')
            + chrome(small,18,13,.8))


def airmail(small):
    art = (metal(cut(11,17,42,29,3),'ice',small)
           + path('M12 19L32 35L52 19L49 17H14Z','garnet')
           + path('M12 45L27 32L32 36L37 32L52 45Z','#a7a7b7')
           + linework('M12 44L27 32M37 32L51 44', '#450413',small,2,1)
           + linework('M12 19L32 35L52 19', NAVY,small,2.2,1.4))
    for i in range(7):
        x = 14+i*5
        art += path(f'M{x} 18H{x+3}L{x+1} 21H{x-2}Z', RED if i%2 else INK)
    art += (dial(31,32,6,'rubyglass',small,ICE) + linework('M28 32L30.4 34.7L34.7 29.4',
            GRAPE,small,2.4,1.8) + chrome(small,28,27,.62))
    return angle(-8,32,31,art)


def notebook(small):
    paper = cut(14,12,34,38,2)
    art = (metal(paper,'ice',small) + path('M14 20V14L16 12H46L48 14V21H14Z','rubyglass')
           + path('M15 21H47V26H15Z','#cbcbd1')
           + linework('M18 28H40M18 34H33M18 40H30', NAVY,small,2.7,1.59))
    for x in (21,31,41):
        art += line(f'M{x} 10V15',INK,4.7) + line(f'M{x} 10V15',ICE,2.5)
    art += (metal('M27 45L29 38L47 20L52 25L34 43Z','copper',small,'#ffd4a4')
            + path('M29 38L34 43L27 45Z','#fce6c5') + path('M27 45L28 42L30 44Z',INK)
            + line('M44 23L49 28',INK,1.6) + trim(small,'M30 37L44 23M16 20H46'))
    return art


def pinned(small):
    note = 'M14 13H50V40L40 50H14Z'
    art = (angle(-9,32,31,metal(cut(15,14,32,34),'garnet',small))
           + angle(5,32,31,metal(note,'rubyglass',small,GOLD)
             + path('M40 50V40H50Z', ICE)
             + path('M15 14H49V20H15Z','#ff5080')
             + linework('M20 25H42M20 32H37M20 39H29',WHITE,small,3,1.64)
             + trim(small,'M16 21H48M39 48V39H48','#9c401e'))
           + line('M29 13L33 23',INK,2.5) + dot(29,13,6,INK)
           + dot(29,13,5,'rubyglass') + dot(27,11.5,1.5,WHITE))
    return art


def datebook(small):
    art = (metal(cut(12,13,39,37,3),'ice',small)
           + path('M12 23V16L15 13H48L51 16V23Z','copper')
           + line('M12 23H51','#9b163b',1.6) + line('M21 11V18M41 11V18',INK,5)
           + line('M21 11V18M41 11V18',ICE,2.9)
           + linework('M19 28H28L25 34L28 35V41H19M34 31L38 28V42', NAVY,small,3.4,2.76)
           + trim(small,'M15 46H32M16 48H34','#657fb5',.98)
           + chrome(small,21,12,.64))
    return art


def contact(small, color='garnet'):
    art = (metal(cut(16,12,32,38,3),color,small) + path('M18 13H23V49H18Z',INK,.7)
           + path('M23 13H41L24 34Z',WHITE,.17))
    for y,col in ((16,GOLD),(24,MINT),(32,ROSE)):
        art += path(cut(47,y,5.5,7,1),col)
    for y in (19,30,41):
        art += line(f'M13 {y}H19',INK,4.9) + line(f'M13 {y}H19',WHITE,2.3)
    return (art + dot(33,24,5.3,WHITE)
            + path('M23.7 40V35L28 31H38L42.5 35V40Z',WHITE)
            + trim(small,'M25 13.5H44M25 42H36',ICE,.91)
            + trim(small,'M25 38V35L28 32H37',VIOLET,1.16) + chrome(small,17,19,.52))


def drive(small):
    top = 'M12 31L20 14H43L51 31V44L47 48H16L12 44Z'
    art = (metal(top,'night',small,SKY) + path('M13 30L21 15H42L50 30Z','rubyglass')
           + line('M14 31H50',SKY,1.55)
           + linework('M17 36H37M17 42H31',PINK,small,2.6,1.53)
           + dot(45,36,1.85,MINT) + dot(40,36,1.4,GOLD)
           + line('M25 21L31 14L37 21M31 15V29',NAVY,5.8)
           + linework('M25 20L31 13L37 20M31 13V28',WHITE,small,3.9,3.1))
    return (art + trim(small,'M23 17L17 28M41 17L47 28M14 34V43L17 46H32')
            + chrome(small,21,15,.8))


def radar(small):
    art = dial(32,31,20,'sonar',small,ICE)
    for r in (7.6,14):
        art += ring(r,PINK,1.37 if small else .76,32,31,.75)
    art += (line('M13 31H51M32 12V50', PINK, .83,.68)
            + path('M32 31V12A19 19 0 0 1 49 22Z',RED,.58)
            + line('M32 31L49 22',WHITE,1.5)
            + dot(39,19,2.27,GOLD) + dot(32,31,2,WHITE))
    if not small:
        art += ticks(32,31,18.7,24,WHITE) + ring(4,GOLD,.88,39,19,.8)
    return (art + metal('M23 44L16.5 33V28L20 24H26L30 28V33Z','rubyglass',small,WHITE)
            + dot(23,30,3.1,WHITE) + chrome(small,18,17,.82))


def easel(small, color='rubyglass', graph='trend'):
    art = (line('M32 36V46M22 51L32 44L42 51',INK,5.6)
           + line('M32 36V46M22 51L32 44L42 51','nickel',3.7)
           + metal(cut(11,14,42,27),color,small,ICE)
           + line('M11 14H53',INK,4) + line('M11 14H53',ICE,2.2)
           + line('M11 41H53',INK,3.3)+line('M11 41H53','nickel',1.8))
    if graph == 'trend':
        art += (line('M16 20V36H47',ICE,1.6)
                + line('M18 31L25 25L32 29L43 20M37 20H43V26',NAVY,4.7)
                + linework('M18 31L25 25L32 29L43 20M37 20H43V26',GOLD,small,3.5,2.83)
                + trim(small,'M18 23H47M18 28H47M18 33H47',WHITE,.55,.44))
    else:
        art += (path('M26 28H35A9 9 0 1 1 26 19Z',WHITE)
                + path('M28 26V18A8 8 0 0 1 36 26Z',GOLD)
                + linework('M39 22H47M39 28H47M39 34H44',WHITE,small,2.3,1.45))
    return art + chrome(small,16,14,.68)


def numbers(small):
    art = (metal(cut(13,12,37,37,2),'claret',small,MINT)
           + linework('M17 19H45M17 24H44M17 29H44M17 34H44',PINK,small,1.25,.88)
           + linework('M18 39H44',NAVY,small,2.4,1.55))
    for x,y,c in ((18,30,ICE),(25,22,GOLD),(32,26,WHITE),(39,17,MINT)):
        art += line(f'M{x+2.5} {y}V37',INK,6.6) + path(f'M{x} {y}h5V38H{x}Z',c)
        art += trim(small,f'M{x+3.8} {y+1}V37',NAVY,1.1,.35)
    return art + trim(small,'M16 45H31M16 43H25',WHITE,.89) + chrome(small,18,13)


def page(small, color='rubyglass'):
    paper = 'M15 11H39L48 20V48L46 50H15Z'
    return (metal(paper,'ice',small) + path('M15 12H21V49H15Z',color)
            + path('M39 11V20H48Z',color) + line('M39 12V20H47',NAVY,1)
            + linework('M24 19H34M24 25H39M24 31H37M24 37H31',NAVY,small,2.8,1.63)
            + trim(small,'M24 44H32','#6e709c',1.17))


def feather(small, color='copper'):
    tip = 'M24 44L26 34L45 15L52 22L33 41Z'
    return (metal(tip,color,small,GOLD)
            + path('M24 44L26 34L33 41Z','nickel') + line('M24 44L29 39',INK,1.15)
            + line('M29 32L35 38',NAVY,2.4)
            + line('M43 18L49 24',WHITE,1.5)
            + trim(small,'M30 33L44 19M33 35L46 22',ICE,.75,.88))


def tasks(small):
    art = (metal(cut(15,13,34,38,3),'ice',small)
           + metal(cut(23,10,18,7,1.6),'nickel',small)
           + line('M30 13H34',INK,1.31))
    for y,c in ((23,'#009c6a'),(32,'#ff8400'),(41,'#ef2664')):
        art += (ring(3.1,c,1.9,22,y) + line(f'M29 {y}H{42 if y!=41 else 34}',NAVY,2.4))
        if y == 23:
            art += dot(22,y,2.95,c) + line('M20 23L21.5 24.5L24.7 21.4',WHITE,1.36)
        if not small and y<41:
            art += line(f'M29 {y+3.3}H37',NAVY,.68,.72)
    return art + chrome(small,25,11,.64)


def prints(small):
    corner = 'M14 14H49V46L45 50H14Z'
    negative = cut(16,17,31,24,1)
    art = (angle(-10,32,31,metal(cut(12,14,38,34),'rubyglass',small))
           + angle(6,32,31,
                   metal(corner,'nickel',small) + path(negative,'claret')
                   + path('M17 39L25 25L31 32L35 28L46 39Z','ice')
                   + path('M25 25L23 34L35 39H19Z','#747b98')
                   + path('M30 33L35 28L42 36L36 33L32 36Z',WHITE)
                   + lamp(39,22,GOLD,2.55) + line(negative,INK,1.5)
                   + trim(small,'M16 17H47V35M24 27L25 25L31 32')
                   + trim(small,'M17 42H43M17 47H34',INK,.83,.6)
                   + vents(18,43,12,small)))
    return art + chrome(small,18,13,.75)


# Each iCloud desktop ID receives a cloud-shaped mechanical tab.
# The standalone mail and notes clients have their own silhouettes.
CLOUD = {
    'hub': portal, 'drive': drive, 'contacts': contact, 'calendar': datebook,
    'mail': envelope, 'notes': notebook, 'find': radar, 'reminders': tasks,
    'pages': lambda s: page(s) + feather(s), 'numbers': numbers,
    'keynote': easel, 'photos': prints, 'airmail': airmail, 'memo': pinned,
}


def cloud_art(key, small):
    art = CLOUD[key](small)
    if key == 'hub':
        return art + vents(22,20,16,small)
    if key == 'drive':
        art += bevel('M16 30H47',small) + rivet(16,33,small) + rivet(47,33,small)
    elif key == 'mail':
        art += bevel('M14 28L31.5 39.3L49 28',small) + rivet(15,42,small)
    elif key == 'airmail':
        art += line('M28 31L30.2 34L34 29',WHITE,2)
    elif key == 'calendar':
        art += bevel('M14 23H49',small) + rivet(30,18,small)
    elif key == 'contacts':
        art += bevel('M20 22V27M20 34V37',small)
    elif key == 'notes':
        art += bevel('M16 21H45',small) + rivet(44,17,small)
    elif key == 'memo':
        art += bevel('M18 20L46 22',small) + rivet(46,16,small)
    elif key == 'reminders':
        art += path('M16 16L19 14H22V48H18L16 46Z',RED,.16) + bevel('M25 17H39',small)
    elif key == 'pages':
        art += bevel('M18 14V46',small)
    elif key == 'numbers':
        art += bevel('M16 41H47',small) + rivet(16,15,small) + rivet(46,15,small)
    elif key == 'keynote':
        art += bevel('M13 39H51',small) + rivet(14,17,small)
    return art + nimbus(small)


def scaled(art, scale=1.23):
    return prism.svg(move(f'translate(32 31) scale({scale}) translate(-32 -31)',art))


# Desktop and office hardware. Broad faces are solids with an edge, recessed
# screen or hinge. The cut vent is part of the object, never a launcher border.
def keyboard(small, case, keys):
    art = metal(case,'garnet',small)
    for i,d in enumerate(keys):
        art += linework(d,INK,small,4.2,3.45)
        art += linework(d,ICE if i != 2 else PINK,small,2.22,1.62)
    return art


def typewriter(small):
    paper = 'M19 11H44L46 13V31H17V13Z'
    arm = 'M12 27H51L54 45L51 49H13L10 45Z'
    art = (metal(paper,'ice',small) + path('M18 14L21 11H23V26H18Z','rubyglass')
           + linework('M25 16H40M25 20H36M25 24H41',NAVY,small,2.1,1.44)
           + line('M12 26H52',INK,5) + line('M12 26H52','nickel',2.93)
           + line('M11 24V28M53 24V28',INK,4)
           + keyboard(small,arm,('M17 32H21M24 32H28M31 32H35M38 32H42M45 32H47',
                                 'M16 37H19M22 37H26M29 37H33M36 37H40M43 37H48',
                                 'M17 42H22M25 42H39M42 42H47'))
           + trim(small,'M13 45L15 47H49L51 45') + vents(26,45,12,small)
           + lamp(49,29,SKY,1.1) + chrome(small,16,26,.68))
    return art


def cells(small):
    d = 'M13 13L16 10H43L50 17V49L48 51H13Z'
    art = (metal(d,'night',small) + path('M13 14L16 11H42L50 18V22H13Z','rubyglass')
           + path('M42 11V18H50Z','steel') + line('M42 12V18H49',INK,1.18)
           + linework('M17 16H31',WHITE,small,2.55,1.58) + lamp(37,16,MINT,1.35)
           + path('M17 24H46V43H17Z','ice')
           + linework('M17 30H46M17 36H46M26 24V43M36 24V43',NAVY,small,1.87,1.35)
           + path('M26 30H36V36H26Z','garnet')
           + line('M26 30H36V36H26Z',MINT,1.1)
           + vents(17,45,14,small) + trim(small,'M17 22H46M33 46H40M33 48H37',ICE,.86)
           + metal('M38 44L44 50L54 36L51 33L44 43L40 40Z','rubyglass',small,MINT))
    return art + chrome(small,26,31,.71)


def database(small):
    art = ''
    for k, y in enumerate((35,24,13)):
        shell = f'M14 {y+4}C14 {y-3} 50 {y-3} 50 {y+4}V{y+12}C50 {y+19} 14 {y+19} 14 {y+12}Z'
        top = f'M14 {y+4}C14 {y-3} 50 {y-3} 50 {y+4}C50 {y+11} 14 {y+11} 14 {y+4}Z'
        art += metal(shell,'garnet' if k!=1 else 'night',small)
        art += path(top,'nickel') + line(top,INK,1.35)
        art += trim(small,f'M16 {y+8}Q30 {y+14} 48 {y+8}',WHITE,.78)
        art += lamp(45,y+11,MINT if k==2 else RED,1.26)
        if k:
            art += linework(f'M19 {y+11}l5 1.2M27 {y+12.4}h8',PINK,small,2,1.1)
    return (art + ring(3,'ribbon',1.7,32,17) + dot(32,17,1.6,INK)
            + vents(22,45,15,small) + chrome(small,19,14,.8))


def drafting(small):
    art = (line('M13 43Q19 50 32 50T51 43',INK,4.38)
           + linework('M13 43Q19 50 32 50T51 43',RED,small,2.6,1.8)
           + metal('M14 50L27 15L34 20L19 47Z','nickel',small)
           + metal('M49 50L36 15L29 20L44 47Z','rubyglass',small)
           + line('M18 31H46',INK,4.5) + line('M18 31H46',WHITE,2)
           + metal(cut(29,27,6,8,1),'steel',small)
           + line('M32 11V17',INK,7) + line('M32 11V17',RED,4.1)
           + dial(32,18,6,'garnet',small) + dot(32,18,2.4,WHITE)
           + trim(small,'M21 39L27 23M40 39L35 24') + vents(26,44,12,small)
           + chrome(small,28,14,.63))
    return art


def formula(small):
    shell = 'M13 15L17 11H46L50 15V45L46 49H17L13 45Z'
    radical = 'M15 28H20L25 40L32 18H48'
    return (metal(shell,'night',small) + path('M14 15L18 12H47L33 16H20L14 29Z','rubyglass')
            + line(radical,INK,6.1) + linework(radical,WHITE,small,4,3.2)
            + linework('M33 27L42 36M42 27L33 36',RED,small,3,2.35)
            + line('M43 22H46V25H43V27H47',ICE,1.28)
            + rivet(17,18,small) + rivet(46,44,small)
            + bevel('M16 43L19 46H44',small) + vents(22,44,16,small)
            + chrome(small,32,18,.74))


def documents(small):
    art = ''
    for degree, color in ((-18,'garnet'),(15,'night'),(0,'ice')):
        art += angle(degree,32,31,metal('M19 13H39L46 20V49H19Z',color,small))
    return (art + path('M39 13V20H46Z','rubyglass') + line('M39 13V20H46',INK,1.3)
            + path('M19 13H23V49H19Z','rubyglass')
            + linework('M27 24H41M27 30H37M27 36H41',NAVY,small,2.55,1.73)
            + vents(26,42,15,small) + chrome(small,20,13,.72))


def calendar(small):
    art = (metal(cut(13,14,38,36,3),'night',small)
           + path('M13 21V16L16 14H48L51 17V22H13Z','rubyglass')
           + bevel('M15 22H49',small) + line('M23 11V17M41 11V17',INK,5.46)
           + line('M23 11V17M41 11V17','ice',3.34))
    for row in range(3):
        for col in range(4):
            x,y = 17+8*col,25+6*row
            art += path(cut(x,y,5.4,4.34,.65),RED if (row,col)==(1,2) else 'ice')
    return (art + vents(25,44,14,small) + rivet(17,46,small) + rivet(47,46,small)
            + trim(small,'M16 16H20M26 16H37M44 16H48') + chrome(small,40,12,.61))


def timepiece(small):
    art = dial(32,31,20.4,'night',small)
    if not small:
        art += ticks(32,31,16.6,24,ICE)
    for i in range(4):
        art += angle(i*90,32,31,line('M32 15V18.5',WHITE,2.35))
    art += (path('M15 24A18 18 0 0 1 44 17L25 21L15 38Z',ICE,.15)
            + linework('M23 23L32 31L43 22',WHITE,small,3.83,2.68)
            + linework('M26 36L45 18',RED,small,2,1.28)
            + dot(32,31,3.4,INK) + lamp(32,31,RED,2.57)
            + vents(26,39,12,small) + chrome(small,17,18,.81))
    return art


def drawers(small):
    rail = 'M14 16L21 10H43L50 16V46L46 50H18L14 46Z'
    art = (metal(rail,'night',small) + path('M16 15L22 11H42L48 15Z','nickel')
           + line('M18 15H46',INK,1.61))
    for i,y in enumerate((17,28,39)):
        face = cut(16,y,32,9.5,1.34)
        art += line(face,INK,2.31) + path(face,'rubyglass' if i!=1 else 'nickel')
        art += line(face,PINK if i!=1 else WHITE,.72)
        art += trim(small,f'M17 {y+2}H45L47 {y+3.55}M18 {y+8.1}H43',WHITE,.74,.56)
        if i < 2:
            art += line(f'M25 {y+5}H39',INK,4.69) + line(f'M26 {y+4.7}H38',WHITE,2.36)
            art += trim(small,f'M26 {y+5.7}H38',NAVY,.52)
        else:
            art += vents(25,y+3,14,small)
        art += lamp(44.8,y+5,SKY if i==0 else RED,1.08)
    return art + chrome(small,20,12,.69)


def terminal(small):
    glass = 'M12 18L16 14H48L52 18V43L48 47H16L12 43Z'
    art = (metal(glass,'night',small,ICE)
           + path('M12 19L17 14H47L52 19V21H12Z','rubyglass')
           + path('M14 22H49L38 24L15 39Z',ICE,.064)
           + bevel('M15 43L17 45H47L49 43',small)
           + linework('M18 25L26 31L18 37',WHITE,small,4.29,3.2)
           + linework('M29 37H40',RED,small,3.92,2.9)
           + vents(16,16,12,small))
    for x,col in ((39,RED),(43,GOLD),(47,MINT)):
        art += lamp(x,18,col,1.18)
    if not small:
        art += (line('M30 25H35M37 25H42M30 28H39M30 31H32M34 31H37',ICE,1.07,.65)
                + line('M39 33H42L43 31L45 35L47 30L49 33',RED,1.23)
                + rivet(16,41,small) + rivet(48,41,small))
    return art + chrome(small,16,14,.86)


def text_editor(small):
    return (angle(-7,31,30,metal(cut(14,12,32,37,2),'night',small)
                  + path('M15 13H21V48H15Z','garnet')
                  + linework('M24 18H40M24 24H35M24 30H31',ICE,small,2.8,1.55)
                  + trim(small,'M17 15V46',WHITE,.79) + vents(20,41,13,small))
            + translate(1,2,feather(small,'rubyglass')) + chrome(small,44,20,.86))


def calculator(small):
    art = (metal(cut(15,11,34,40,3),'night',small)
           + path(cut(18,14,28,10,1.1),'claret') + line(cut(18,14,28,10,1.1),RED,1.2)
           + linework('M29 16H34V19H29V22H34M42 22V16L38 20H44',WHITE,small,1.6,1.12)
           + trim(small,'M20 17H24M20 20H23',SKY,1.22))
    for y in (27,34,41):
        for x in (18,25,32,39):
            art += path(cut(x,y,5.7,5.68,.88),'ice' if x<39 else 'rubyglass')
            art += trim(small,f'M{x+.8} {y+5}h4.1',INK,.72,.45)
    return (art + line('M40 30H44M42 28V32M40 37H44M40 43H44M40 45H44',WHITE,.83)
            + vents(18,17,8,small) + chrome(small,19,12,.63))


def magnifier(small, color='glass'):
    art = (line('M38 38L50 50',INK,9.3) + line('M38 38L50 50','nickel',6.34)
           + line('M43 43L50 50','rubyglass',4.83)
           + dial(28,27,16.4,color,small)
           + path('M15 28L20 18L30 14L37 17L25 20Z',WHITE,.41)
           + trim(small,'M17 22L21 17L28 15',WHITE,1.2)
           + chrome(small,18,16,.8))
    return art


def images(small):
    return (magnifier(small,'claret') + dot(33,22,3,ICE)
            + path('M17 32L24 22L29 29L32.5 26L39 34H19Z','ice')
            + path('M18 33L24 23L22 33Z','#778198')
            + vents(23,35,11,small))


def bag(small):
    return (line('M23 23V18A9 9 0 0 1 41 18V23',INK,6)
            + line('M23 23V18A9 9 0 0 1 41 18V23','ice',3.63)
            + metal('M15 21H49L53 46L49 50H15L11 46Z','rubyglass',small)
            + path('M16 22H48L20 27L13 44Z',WHITE,.19)
            + path('M46 23L49 47H43Z',INK,.54)
            + line('M32 26V39M25 33L32 40L39 33',INK,5.3)
            + linework('M32 26V39M25 33L32 40L39 33',WHITE,small,4.1,3.1)
            + lamp(22,24,ICE,1.1) + lamp(42,24,ICE,1.1)
            + vents(23,44,18,small) + chrome(small,26,11,.75))


DESKTOP = {
    'terminal': terminal, 'files': drawers, 'editor': text_editor, 'calendar': calendar,
    'clock': timepiece, 'calculator': calculator, 'images': images, 'software': bag,
}

OFFICE = {
    'office': documents, 'writer': typewriter, 'calc': cells,
    'impress': lambda s: easel(s,'garnet','pie') + vents(25,38,14,s),
    'draw': drafting, 'base': database, 'math': formula,
}


# These are icon identifiers for file and theme lookups. Each alias refers to an
# original object drawing, never to an installed image or an official app mark.
CLOUD_IDS = {
    'icloud-for-linux_' + item: 'cloud-' + item for item in
    'calendar contacts drive find keynote mail notes numbers pages photos reminders'.split()
}
CLOUD_IDS.update({'icloud-mail_icloud-mail': 'cloud-airmail',
                  'icloud-notes_icloud-notes': 'cloud-memo'})

ALIASES = {
    'cloud-hub': 'icloud icloud-for-linux icloud.com www.icloud.com webapp-icloud',
    'cloud-mail': 'mail.icloud.com webapp-icloud-mail',
    'cloud-airmail': 'icloud-mail',
    'cloud-memo': 'icloud-notes',
    'cloud-notes': 'notes.icloud.com webapp-icloud-notes',
    'cloud-find': 'icloud-find-my icloud-findmy find.icloud.com',
    'terminal': 'org.gnome.Terminal org.gnome.Console gnome-terminal kgx utilities-terminal konsole org.kde.konsole',
    'files': 'org.gnome.Nautilus nautilus system-file-manager org.kde.dolphin dolphin',
    'editor': 'org.gnome.TextEditor org.kde.kate org.kde.kwrite accessories-text-editor kate kwrite gedit org.gnome.gedit',
    'calendar': 'org.gnome.Calendar org.kde.korganizer x-office-calendar korganizer gnome-calendar',
    'clock': 'org.gnome.clocks org.kde.kclock gnome-clocks kclock',
    'calculator': 'org.gnome.Calculator org.kde.kcalc accessories-calculator gnome-calculator kcalc',
    'images': 'org.gnome.Loupe org.kde.gwenview org.gnome.eog eog gwenview loupe',
    'software': 'org.gnome.Software gnome-software org.kde.discover plasma-discover plasmadiscover',
    'office': 'libreoffice libreoffice-startcenter org.libreoffice.LibreOffice libreoffice_libreoffice',
    'writer': 'libreoffice-writer org.libreoffice.LibreOffice.writer libreoffice_writer ooo-writer',
    'calc': 'libreoffice-calc org.libreoffice.LibreOffice.calc libreoffice_calc ooo-calc',
    'impress': 'libreoffice-impress org.libreoffice.LibreOffice.impress libreoffice_impress ooo-impress',
    'draw': 'libreoffice-draw org.libreoffice.LibreOffice.draw libreoffice_draw ooo-draw',
    'base': 'libreoffice-base org.libreoffice.LibreOffice.base libreoffice_base ooo-base',
    'math': 'libreoffice-math org.libreoffice.LibreOffice.math libreoffice_math ooo-math',
}


def globe(small, color='glass', edge=ICE):
    meridians = 'M32 12C18 15 18 47 32 50C46 47 46 15 32 12ZM32 13V49'
    parallels = 'M13 31H51M17 20Q32 29 47 20M17 42Q32 33 47 42'
    surface = (dial(32,31,20,color,small,edge)
               + linework(parallels,ICE,small,1.9,1.13)
               + linework(meridians,edge,small,2.12,1.17)
               + path('M15 26A17 17 0 0 1 35 14L22 19Z',WHITE,.35))
    return angle(-18,32,31,surface)


def compass(small):
    art = globe(small,'claret',GOLD)
    if not small:
        art += ticks(32,31,18.4,36,GOLD)
    rose = ('M18 15L36 27L46 47L28 35Z')
    art += (line(rose,INK,3.67) + path(rose,'ice') + path('M18 15L36 27L28 35Z','copper')
            + path('M18 15L32 31L28 35Z',ORANGE) + path('M32 31L46 47L36 27Z','#596678')
            + line(rose,WHITE,.91) + dot(32,31,4.6,INK) + dot(32,31,3.45,'alloy')
            + lamp(32,31,GOLD,1.8) + vents(26,41,12,small)
            + chrome(small,18,15,.92) + chrome(small,46,47,.76))
    return art


def orbit(small):
    shell = globe(small,'night',SKY)
    arc = 'M11 42C4 34 43 13 54 18C62 25 23 49 11 42Z'
    band = 'M11 42C19 49 61 25 54 18'
    # The far side of the orbital hoop passes behind the meridians.
    return (line(arc,INK,4.57) + line(arc,'nickel',2.55) + shell
            + line(band,INK,5.2) + linework(band,'ribbon',small,3.44,2.85)
            + trim(small,band,WHITE,.47) + lamp(44,33,SKY,2.85)
            + lamp(18,41,WHITE,1.65) + vents(26,42,12,small)
            + chrome(small,44,33,.81))


def browser(small):
    browser_face = 'M11 16L14 12H46L50 16V43L46 47H14L11 44Z'
    art = (metal(browser_face,'night',small)
           + path('M11 19L15 13H46L49 16V21H11Z','garnet')
           + line('M12 21H48',INK,1.44)
           + path('M15 20L18 15H29L33 20Z','ice')
           + trim(small,'M18 19H29',NAVY,.9)
           + linework('M16 26H26M16 31H23M16 36H20',ICE,small,2.23,1.29)
           + vents(16,41,12,small))
    for x,col in ((37,RED),(41,GOLD),(45,MINT)):
        art += lamp(x,17.5,col,1.23)
    art += (line('M43 40L52 49',INK,8.82) + line('M43 40L52 49','nickel',6.4)
            + line('M45 42L52 49','rubyglass',3.88)
            + dial(37,33,11.65,'glass',small) + path('M29 34Q29 25 39 25L34 28Z',WHITE,.7)
            + trim(small,'M31 38L37 40L43 37',PINK,.81) + chrome(small,30,26,.78))
    return art


def web(small):
    cursor = 'M32 26L54 39L45 41L50 49L45 52L40 43L34 50Z'
    return (globe(small) + metal(cursor,'ice',small)
            + path('M35 30L48 38L40 39L36 44Z','rubyglass')
            + vents(18,34,12,small) + chrome(small,20,16,.78))


def shield(small):
    d = 'M12 17L31 10L51 17V31L46 41L32 52L18 42L12 31Z'
    return (metal(d,'garnet',small) + path('M14 18L32 12V49L20 40L14 31Z',INK,.39)
            + bevel('M15 19L31 13L48 19',small) + line('M25 28V24A7 7 0 0 1 39 24V28',INK,5.61)
            + line('M25 28V24A7 7 0 0 1 39 24V28','ice',3.23)
            + metal(cut(21,26,22,13),'nickel',small)
            + dot(32,31,2.14,INK) + line('M32 32V35',INK,2.12)
            + rivet(24,32,small) + rivet(40,32,small)
            + vents(26,41,12,small) + chrome(small,26,20,.59))


def express(small):
    lightning = 'M35 13H48L38 27H48L27 51L31.5 36H21Z'
    return (angle(-9,32,31,metal(cut(11,19,40,28),'garnet',small,ICE)
                  + path('M12 21L31 34L50 21V45H12Z','nickel')
                  + linework('M12 21L31 35L50 21',WHITE,small,2.88,1.75)
                  + linework('M13 44L25 31M38 31L49 44',INK,small,1.7,.84))
            + metal(lightning,'rubyglass',small,GOLD) + path('M35 14H41L27 33Z',GOLD,.77)
            + line('M12 14H26M10 19H20',INK,4.8) + linework('M12 14H26M10 19H20',ICE,small,2.53,2.14)
            + vents(14,42,11,small,-8) + chrome(small,38,13,.8))


def mail_clock(small):
    art = envelope(small,'garnet')
    return (art + dial(42,39,11,'night',small,ICE)
            + linework('M42 32V39L48 42',WHITE,small,2.51,1.83)
            + lamp(42,39,RED,1.49) + chrome(small,35,31,.59) + vents(17,42,11,small))


def bubbles(small):
    back = 'M21 16L25 12H49L53 16V32L49 36H46L47 43L37 36H25L21 32Z'
    face = 'M11 26L15 22H38L42 26V41L38 45H25L16 51V45H15L11 41Z'
    art = (metal(back,'ice',small,SKY) + path('M24 20L27 14H48L51 17V22Z',WHITE,.5)
           + trim(small,'M30 17H45M44 27H49M45 32H49',NAVY,1.25)
           + metal(face,'rubyglass',small) + path('M12 31L16 23H36L21 26Z',WHITE,.29))
    for x in (19,26,33):
        art += dot(x,31,2.5,INK) + dot(x,31,1.95,WHITE)
    return art + vents(20,38,13,small) + chrome(small,15,23,.66)


def messages(small):
    balloon = 'M12 20L18 14H46L52 20V40L47 45H33L22 51L23 45H17L12 40Z'
    arrow = 'M24 22L33 30L24 38M35 22L44 30L35 38'
    return (metal(balloon,'night',small,SKY) + path('M14 25L18 16H45L25 19Z','garnet')
            + line('M10 28H22M10 33H19',INK,4.5) + linework('M10 28H22M10 33H19',SKY,small,2.33,1.47)
            + line(arrow,INK,6.16) + linework(arrow,'rubyglass',small,4.65,3.85)
            + trim(small,arrow,WHITE,.69,.88) + vents(31,40,13,small)
            + chrome(small,19,15,.9))


def headset(small):
    band = 'M14 34V27L18 17L26 12H38L46 17L50 27V34'
    art = (line(band,INK,8.68) + line(band,'alloy',6.22) + line(band,INK,3.88)
           + linework(band,'rubyglass',small,3.41,2.25)
           + line('M49 38V45L44 49H34',INK,5.74)
           + line('M49 38V45L44 49H34','nickel',3.1)
           + metal(cut(26,46,12,5),'garnet',small) + lamp(35,48.5,MINT,1.1))
    for side in (1,-1):
        part = (metal('M11 30L15 26H20L23 29V41L20 44H15L11 40Z','garnet',small)
                + path('M17 27H21V43H17Z','night') + bevel('M14 31V39',small)
                + rivet(19,31,small) + rivet(19,39,small))
        art += part if side==1 else move('translate(64 0) scale(-1 1)',part)
    for x,h in ((27,6),(32,13),(37,8)):
        art += line(f'M{x} {33-h/2}v{h}',VIOLET if x!=32 else WHITE,2.63)
    return art + vents(26,11,12,small) + chrome(small,21,14,.7)


BROWSERS = {'compass': compass, 'orbit': orbit, 'browser': browser, 'web': web, 'shield': shield}
COMMUNICATION = {'express': express, 'mail-clock': mail_clock, 'bubbles': bubbles,
                 'messages': messages, 'headset': headset}
ALIASES.update({
    'compass': 'firefox firefox-esr firefox-developer-edition firefox-devedition firefox-nightly org.mozilla.firefox firefox_firefox',
    'orbit': 'chromium chromium-browser org.chromium.Chromium chromium_chromium',
    'browser': 'google-chrome google-chrome-stable google-chrome-beta google-chrome-unstable com.google.Chrome chrome',
    'web': 'epiphany org.gnome.Epiphany gnome-web',
    'shield': 'brave-browser brave-browser-beta brave-browser-nightly com.brave.Browser brave brave_brave',
    'express': 'thunderbird thunderbird-esr org.mozilla.Thunderbird thunderbird_thunderbird',
    'mail-clock': 'evolution org.gnome.Evolution mail-client',
    'bubbles': 'signal-desktop org.signal.Signal signal-desktop_signal-desktop',
    'messages': 'telegram telegram-desktop org.telegram.desktop telegram-desktop_telegram-desktop',
    'headset': 'discord com.discordapp.Discord discord_discord',
})


def code_window(small):
    shell = 'M11 15L14 12H46L53 19V46L50 49H14L11 46Z'
    editor = cut(20,21,30,24,1.5)
    braces = 'M29 27L23 33L29 39M41 27L47 33L41 39'
    art = (metal(shell,'night',small)
           + path('M12 18V16L15 13H45L51 19H12Z','rubyglass')
           + path(editor,INK) + line(editor,'nickel',1.03)
           + linework(braces,ICE,small,3.89,2.84)
           + linework('M38 24L32 42',RED,small,3.57,2.79)
           + linework('M14 24H17M14 29H17M14 34H17M14 39H17',SKY,small,1.78,1.31)
           + trim(small,'M23 23H33M41 43H48',SKY,.77)
           + vents(16,14,14,small) + lamp(42,16,SKY,1.1) + lamp(38,16,MINT,1.1))
    return art + chrome(small,16,13,.83)


def workshop(small):
    jaw = 'M12 14L20 21L24 17L17 10L25 11L30 16V23L49 42L50 47L47 50L42 49L23 30H16L11 24Z'
    hammer = 'M29 18L35 12L41 11L46 15L51 16L53 20L48 25L46 22L42 26L38 22L34 25L31 22Z'
    art = (metal(jaw,'nickel',small) + path('M27 25L48 45L45 48L24 28Z','claret')
           + dot(45,45,1.7,INK)
           + metal('M14 42L35 21L41 26L20 49L16 50L12 46Z','rubyglass',small)
           + metal(hammer,'ice',small) + line('M40 13L48 22',INK,1.46)
           + trim(small,'M13 45L34 24M15 46L29 32')
           + vents(13,40,12,small,-45)
           + bevel('M49 11L52 8M44 10V8',small) + chrome(small,43,11,.61))
    return art


def branches(small):
    track = 'M20 16V45H35M20 37C20 26 44 35 44 20'
    art = (line(track,INK,10.74) + line(track,'nickel',7.91)
           + line(track,INK,5.3) + line(track,'rubyglass',3.84))
    for x,y in ((20,17),(20,45),(44,18)):
        art += dial(x,y,6.3,'night',small) + lamp(x,y,SKY if y==18 else RED,2.39)
        art += chrome(small,x-3,y-5,.52)
    return (art + metal(cut(30,37,21,11,2.4),'steel',small)
            + vents(34,41,13,small) + trim(small,'M33 39H48'))


def paintbrush(small):
    pigment = 'M11 41C15 24 32 11 50 16Q30 14 25 30Q21 39 41 39L49 35Q45 48 26 49Q17 49 11 41Z'
    bristle = 'M21 41L23 31L29 26L36 33L30 40L18 44Z'
    shaft = 'M28 26L44 12Q49 9 52 12Q54 16 49 21L36 34Z'
    return (metal(pigment,'rubyglass',small) + path('M13 41Q17 26 32 21L24 28L20 39Z',PINK,.5)
            + trim(small,'M16 39Q18 32 23 28M21 47Q37 46 44 42',WHITE,.94)
            + metal(bristle,'ice',small) + path('M19 43L23 31L30 37Z','claret')
            + metal(shaft,'night',small) + path('M29 26L34 21L41 28L36 33Z','nickel')
            + line('M34 21L41 28',INK,1.55) + trim(small,'M37 21L46 13L49 13')
            + vents(38,17,12,small,-45) + lamp(16,24,ROSE,1.93) + lamp(12,29,GOLD,.97)
            + chrome(small,34,23,.67))


def palette(small):
    body = 'M32 11C46 11 55 20 52 31L49 35H40L36 39L38 44L36 49L31 51C19 51 11 42 11 31S20 11 32 11Z'
    art = (metal(body,'garnet',small)
           + path('M13 35Q11 17 31 13L23 18L15 27Z',ICE,.27)
           + trim(small,'M14 37Q18 48 30 48M34 14Q48 14 50 29')
           + dot(29,34,4.17,INK) + ring(4.14,ICE,.79,29,34))
    for x,y,c in ((18,31,SKY),(22,22,MINT),(31,18,GOLD),(40,21,RED),(45,28,VIOLET)):
        art += lamp(x,y,c,2.9 if small else 2.38)
    return art + vents(20,41,14,small,17) + chrome(small,25,13,.74)


def bezier(small):
    curve = 'M14 43C14 17 48 45 49 16'
    tip = 'M16 13L34 18L40 25L28 36L21 31Z'
    art = (line('M14 23V43M49 16V37',INK,3.86) + line('M14 23V43M49 16V37',SKY,1.63)
           + line(curve,INK,7.23) + line(curve,'rubyglass',4.71)
           + trim(small,curve,WHITE,.74))
    for x,y in ((14,23),(49,37)):
        art += lamp(x,y,SKY,1.86)
    for x,y in ((14,43),(49,16)):
        art += metal(cut(x-3.3,y-3.3,6.6,6.6,.6),'ice',small)
    return (art + metal('M28 36L40 25L52 40L42 50Z','claret',small)
            + metal(tip,'nickel',small) + line('M17 14L27 24',INK,1.89)
            + dot(27,24,2.66,INK) + dot(27,24,1.28,RED)
            + line('M28 36L40 25',WHITE,1.44)
            + vents(35,38,12,small,46) + chrome(small,17,13,.81))


def mesh(small):
    d = 'M13 21L32 11L51 21V42L32 52L13 42Z'
    art = (metal(d,'night',small) + path('M14 21L32 12L50 21L32 31Z','ice')
           + path('M14 22L31 31V50L14 41Z','rubyglass')
           + linework('M13 21L32 31L51 21M32 31V51',ICE,small,2.22,1.35)
           + trim(small,'M23 17L42 26V46M23 46V26L41 17M14 31L32 41L50 31',WHITE,.79)
           + path('M33 31L49 22L40 34L33 40Z',WHITE,.17))
    for x,y in ((13,21),(51,21),(32,31),(32,11),(32,51)):
        art += lamp(x,y,GOLD if y==31 else RED,1.47)
    return art + vents(17,38,11,small,28) + chrome(small,34,12,.82)


def clap(small):
    hinge = cut(11,17,40,8,1.4)
    board = cut(12,24,40,25,2)
    top = metal(hinge,'night',small)
    art = metal(board,'night',small)
    for x in (14,24,34,44):
        top += path(f'M{x} 18h5l-4 6h-5Z','ice')
        art += path(f'M{x} 25h5l3 5h-5Z','rubyglass')
    art += angle(-11,12,24,top)
    art += (line('M14 31H50',INK,1.28) + metal('M26 32L39 38L26 45Z','copper',small,GOLD)
            + vents(36,44,12,small) + lamp(16,36,ORANGE,1.34)
            + rivet(15,23,small,1.28) + trim(small,'M14 44L17 47H24'))
    return art + chrome(small,18,17,.68)


def recording(small):
    d = 'M11 23L14 19H21L24 13H38L42 19H50L53 22V44L49 48H15L11 44Z'
    art = (metal(d,'night',small) + path('M12 23L15 20H50L52 22V28H12Z','garnet')
           + line('M13 28H51',INK,1.25)
           + path(cut(24,15,13,4,1),'nickel')
           + dial(30,33,13.8,'glass',small))
    if not small:
        for k in range(6):
            art += angle(60*k,30,33,
                         path('M20 29L24 24L30 23L36 25L27 28L23 36Z','steel',.67)
                         + line('M35 25L27 28L23 36',INK,.78))
    art += (dot(30,33,5.88,INK) + ring(5.67,RED,1.22,30,33)
            + dot(28,31,2,ICE) + lamp(48,23,RED,2.1) + vents(42,37,11,small,90)
            + rivet(15,42,small))
    return art + chrome(small,23,23,.78)


def audio(small):
    wave = 'M10 30H14L17 23L20 38L24 16L28 46L32 20L35 35L39 13L43 41L46 23L49 30H54'
    art = (line(wave,INK,6.67) + line(wave,'alloy',4.64)
           + linework(wave,'rubyglass',small,2.89,2.59)
           + metal(cut(12,43,40,8,2),'night',small)
           + vents(24,45,16,small) + lamp(17,47,SKY,1.3) + lamp(47,47,MINT,1.3))
    if not small:
        art += (trim(small,wave,WHITE,.57)
                + trim(small,'M11 15H18M11 18H15M44 15H52M48 18H52',ICE,1.16))
    return art + chrome(small,39,13,.86)


def timeline(small):
    art = (metal(cut(11,14,42,34,3),'night',small)
           + path('M12 15H52V21H12Z','nickel')
           + path('M15 24H32V30H15ZM34 33H48V39H34Z','rubyglass')
           + path('M34 24H48V30H34ZM15 33H27V39H15Z','ice')
           + line('M29 43V15',INK,4.77) + line('M29 43V15',RED,2.51)
           + metal('M24 12H34V16L29 21L24 16Z','garnet',small)
           + vents(34,42,14,small) + lamp(16,44,SKY,1.25))
    if not small:
        art += ''.join(line(f'M{x} 16V{20 if x%6==0 else 18}',INK,.97) for x in range(15,50,3))
        art += trim(small,'M16 25H26M35 34H46M17 35H24',WHITE,.77)
    return art + chrome(small,28,12,.58)


DEVELOPMENT = {'code': code_window, 'workshop': workshop, 'branches': branches}
STUDIO = {'paintbrush': paintbrush, 'palette': palette, 'bezier': bezier, 'mesh': mesh,
          'clap': clap, 'recording': recording, 'audio': audio, 'timeline': timeline}
ALIASES.update({
    'code': 'code code-oss code-insiders visual-studio-code com.visualstudio.code code_code codium vscodium com.vscodium.codium',
    'workshop': 'gnome-builder org.gnome.Builder',
    'branches': 'git-gui gitk gitg org.gnome.gitg github-desktop io.github.shiftey.Desktop',
    'paintbrush': 'krita org.kde.krita krita_krita',
    'palette': 'gimp gimp-3.0 gimp-2.10 org.gimp.GIMP gimp_gimp',
    'bezier': 'inkscape org.inkscape.Inkscape inkscape_inkscape',
    'mesh': 'blender org.blender.Blender blender_blender',
    'clap': 'vlc org.videolan.VLC vlc_vlc',
    'recording': 'obs obs-studio com.obsproject.Studio obs-studio_obs-studio',
    'audio': 'audacity org.audacityteam.Audacity audacity_audacity',
    'timeline': 'kdenlive org.kde.kdenlive kdenlive_kdenlive',
})


# Desktop filenames, startup classes and predictable names for web-app shortcuts.
# Absolute Icon= paths still require an independent per-user launcher override.
for desktop_id, subject in CLOUD_IDS.items():
    service = subject.removeprefix('cloud-')
    names = [desktop_id]
    if desktop_id.startswith('icloud-for-linux_'):
        names += [f'icloud-for-linux.{service}', f'icloud-for-linux-{service}',
                  f'icloud.com-{service}', f'webapp-icloud-{service}']
        if service not in ('mail', 'notes'):
            names.append(f'icloud-{service}')
    names.extend(ALIASES.get(subject, '').split())
    ALIASES[subject] = ' '.join(dict.fromkeys(names))

DRAWINGS = DESKTOP | OFFICE | BROWSERS | COMMUNICATION | DEVELOPMENT | STUDIO
SCALE = {'orbit': 1.17, 'cloud-airmail': 1.19, 'audio': 1.15, 'express': 1.20,
         'workshop': 1.18, 'clap': 1.20, 'cloud-memo': 1.19, 'software': 1.18}
OFFSET = {'software': (0, 1.5), 'cloud-memo': (0, 1), 'workshop': (0, 1),
          'cloud-notes': (-.65, .7), 'cloud-pages': (-1.3, 0), 'cloud-reminders': (-1.3, 0),
          'cloud-find': (-.6, 0), 'cloud-drive': (-.6, 0)}


def lookup():
    """Map exact icon IDs to subjects without probing the computer."""
    result = {}
    if set(ALIASES) != set(DRAWINGS) | {'cloud-' + item for item in CLOUD}:
        raise ValueError('Unmapped or missing launcher subject')
    for key, names in ALIASES.items():
        for name in names.split():
            if name in result or '/' in name or '..' in name:
                raise ValueError(f'Conflicting or invalid icon name {name!r}')
            result[name] = key
    return result


@lru_cache(maxsize=180)
def render(subject, small):
    if subject.startswith('cloud-'):
        art = cloud_art(subject[6:], small)
    else:
        art = DRAWINGS[subject](small)
    if subject in OFFSET:
        art = translate(*OFFSET[subject], art)
    return scaled(art, SCALE.get(subject, 1.23))


def assets():
    for name, subject in sorted(lookup().items()):
        for tier in ('small', 'scalable'):
            yield Path('apps', tier, name + '.svg'), render(subject, tier == 'small')


def sources():
    return [('apps', name, 'prism-launcher', 'draw:' + subject)
            for name, subject in sorted(lookup().items())]


def export(directory):
    """Export just the drawings and catalog entries to an empty new directory."""
    directory.mkdir(exist_ok=False)
    for tier in ('small', 'scalable'):
        (directory / 'apps' / tier).mkdir(parents=True)
    for relative, data in assets():
        with (directory / relative).open('x', encoding='utf8') as f:
            f.write(data)
    with (directory / 'SOURCES.tsv').open('x', encoding='utf8') as f:
        f.write('context\tname\tmethod\tsource\n')
        for entry in sources():
            f.write('\t'.join(entry) + '\n')


def verify(directory):
    catalog = set((directory / 'SOURCES.tsv').read_text(encoding='utf8').splitlines())
    missing = [row[1] for row in sources() if '\t'.join(row) not in catalog]
    if missing:
        raise SystemExit(f'Missing or differently attributed launcher entries: {missing[:5]}')
    for relative, data in assets():
        if (directory / relative).read_bytes() != data.encode('utf8'):
            raise SystemExit(f'Drawing differs: {relative}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    run = parser.add_mutually_exclusive_group(required=True)
    run.add_argument('--check', type=Path, metavar='THEME', help='Check this set in a finished theme')
    run.add_argument('--output', type=Path, metavar='NEW_DIR', help='Export a new set for editing')
    args = parser.parse_args()
    if args.output:
        export(args.output)
    else:
        verify(args.check)
    print(f'{len(ALIASES)} original subjects, {len(lookup())} launcher names, {len(lookup())*2} SVGs')
