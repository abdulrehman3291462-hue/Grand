"""Scenes and effects taken from the trailer."""
import math, random
from ursina import Entity, Mesh, Vec3, color, time, destroy, distance_xz
import world
from world import rgb, neon

def unlit(**kw):
    e = Entity(**kw); e.setShaderOff(20)
    return e

def cone(radius, height):
    ring = [(math.cos(i*math.pi/6)*radius, -height, math.sin(i*math.pi/6)*radius) for i in range(12)]
    verts = []
    for i in range(12): verts += [(0,0,0), ring[i], ring[(i+1)%12]]
    return Mesh(vertices=verts, triangles=list(range(len(verts))))

def person(x,z,shirt):
    for y,s,c in ((.45,(.3,.9,.22),rgb(45,55,90)), (1.2,(.46,.65,.28),shirt)):
        Entity(model="cube", position=(x,y,z), scale=s, color=c)
    Entity(model="sphere", position=(x,1.72,z), scale=.36, color=rgb(205,150,115))

class Look:
    def __init__(self, game):
        self.g, self.t, self.puff, self.angle = game, 0, 0, 38
        self.drawbridge(); self.club()

    def drawbridge(self):
        grey, road = rgb(150,155,165), rgb(75,78,88)
        for side in (-1,1):
            Entity(model="cube", position=(side*37,5,-104), scale=(46,.8,9), color=road)
            for x in (14,34,54):
                Entity(model="cube", position=(side*x,2.4,-104), scale=(3,5,7), color=grey)
            for x in range(16,60,6):
                unlit(model="sphere", position=(side*x,6.6,-99.6), scale=.5, color=rgb(255,220,140))
        self.leaves = []
        for side in (-1,1):
            pivot = Entity(position=(side*14,5,-104))
            Entity(parent=pivot, model="cube", x=-side*6.7, scale=(13.4,.8,9), color=road)
            for z in (-4.3,4.3):
                Entity(parent=pivot, model="cube", position=(-side*6.7,.8,z), scale=(13.4,.5,.3), color=grey)
            for z in (-.2,.2):
                Entity(parent=pivot, model="cube", position=(-side*6.7,.45,z), scale=(13,.05,.15), color=rgb(255,200,40))
            unlit(parent=pivot, model="sphere", position=(-side*13,1.6,-4.3), scale=.7, color=color.red)
            self.leaves.append((pivot,side))

    def club(self):
        pink, cyan = rgb(255,60,190), rgb(60,235,255)
        for w,h,y in ((3.4,4,10.5),(2.2,3,12),(1,3,13.5)):        # stepped art-deco tower
            Entity(model="cube", position=(-20,y,41.4), scale=(w,h,1), color=rgb(150,170,215))
            for s in (-w/2,w/2): neon((-20+s,y,40.85),(.14,h,.14),cyan)
        neon((-20,12,40.8),(.35,7,.2),pink)
        for s in (-4.2,4.2):                                      # framed windows
            for dx in (-1.5,1.5): neon((-20+s+dx,2.2,40.7),(.14,2.4,.14),pink)
            for dy in (1,3.4): neon((-20+s,dy,40.7),(3.1,.14,.14),pink)
        neon((-20,4,40.2),(12.6,.3,1.4),pink)
        for i,x in enumerate((-27,-25.5,-17,-14.5,-13)):
            person(x,38.5-(i%2),rgb(*random.choice([(220,80,80),(80,140,90),(230,230,220),(90,90,180)])))

    def smoke(self, pos, col, size):
        e = unlit(model="sphere", position=pos, scale=size*.4, color=col)
        e.animate_scale(size*2,.7); e.animate_y(e.y+1,.7); destroy(e,delay=.7)

    def update(self):
        g, dt = self.g, time.dt
        self.t += dt; self.puff -= dt
        raised = 38 if g.cops.stars or g.gfx.night() else 0
        self.angle += (raised-self.angle)*min(1,dt*.8)
        for pivot,side in self.leaves: pivot.rotation_z = self.angle*side
        flash = int(self.t*6)%2
        for u in g.cops.units:
            if hasattr(u,"bar"):
                u.bar[0].color, u.bar[1].color = (color.red,rgb(20,30,90)) if flash else (rgb(90,20,20),color.blue)
            elif u.kind=="heli" and not hasattr(u,"beam"):
                u.beam = unlit(parent=u, model=cone(4.5,15.5), color=rgb(255,245,200,55), double_sided=True)
        v = g.ride
        if v and self.puff<=0:
            back = v.position-v.forward()*2.3
            side = Vec3(v.forward().z,0,-v.forward().x)
            if v.kind=="boat" and abs(v.speed)>5:
                for s in (-.9,.9): self.smoke(back+side*s+Vec3(0,.2,0), rgb(235,255,255,170), 1.1)
                self.puff = .07
            elif v.kind=="car" and abs(v.speed)>14:
                self.smoke(back+side*random.choice((-.9,.9))+Vec3(0,.3,0), rgb(235,232,230,150), .9)
                self.puff = .08
