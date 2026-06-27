import pygame
import math
import random

pygame.init()

# Screen
WIDTH , HEIGTH = 1200, 800
SCREEN = pygame.display.set_mode((WIDTH,HEIGTH))
pygame.display.set_caption('Gravitation')

#image
space = pygame.image.load('images/space.jpg')

# Constant
G = 6.67e-11
AU = 149.6e6 * 1000 ## * 1000 to get meters
SCALE = 250 / AU
dt = 3600 * 24


## Object class (x,y,vx,vy,radius,color,mass)
class Object:

    ## initiates variables
    def __init__(self,x,y,vx,vy,radius,color,mass):
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.radius = radius
        self.color = color
        self.mass = mass

        ## list of past positions
        self.orbit = []

        self.ax = 0
        self.ay = 0
    
    # draw function
    def draw(self,win):
        x = self.x * SCALE + WIDTH /2
        y = self.y * SCALE + HEIGTH / 2
        
        if len(self.orbit) > 2:
            updated_points = []
            for orbit in self.orbit:
                x , y = orbit
                x = x * SCALE + WIDTH /2
                y = y * SCALE + HEIGTH /2
                updated_points.append((x,y))
            pygame.draw.lines(win, (self.color[0]//4,self.color[1]//4,self.color[2]//4),False, updated_points ,4)
        

        pygame.draw.circle(win,self.color,(x,y),self.radius)
        
    def attraction(self,other):
        distance_x = other.x - self.x
        distance_y = other.y - self.y
        distance = math.sqrt(distance_x**2 + distance_y**2)
        f = G * self.mass * other.mass / (distance)**2

        theta = math.atan2(distance_y,distance_x)
        fx = f * math.cos(theta)
        fy = f * math.sin(theta)

        return fx , fy , distance
    
    def update_pos(self,objects):

        ## ∑ F 
        total_fx = total_fy = 0

        ## Computes the force from every other objects for each one
        for object in objects:
            if object == self:
                continue
            fx , fy , distance = self.attraction(object)

            ## Colision case -> the biggest one win
            if distance <= (self.radius + object.radius)/SCALE:
                if object.mass <= self.mass:
                    self.mass += object.mass
                    self.radius += object.radius  /10
                    objects.remove(object)
                else :
                    object.mass += self.mass
                    object.radius += self.radius/10
                    objects.remove(self)
                    
            total_fx += fx
            total_fy += fy
            

        # self.ax = total_fx/self.mass
        # self.ay = total_fy/self.mass
        self.vx += total_fx/self.mass * dt
        self.vy += total_fy/self.mass * dt
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.orbit.append((self.x,self.y))

        ## delete the oldest position after from the last 100 ones
        if len(self.orbit) > 100:
                self.orbit.pop(0)

def main():
    clock = pygame.time.Clock()

    # sun = Object(0, 0, 0, 0, 30, (255,255,0), 1.989e30)

    # Sun
    sun = Object(0, 0, 0, 0, 30, (255,255,0), 1.989e30)

    # Inner planets
    mercury = Object(0.39*AU, 0, 0, 47870, 5, (169,169,169), 3.301e23)
    venus   = Object(0.72*AU, 0, 0, 35020, 8, (218,165,32), 4.867e24)
    earth   = Object(1.0*AU, 0, 0, 29780, 10, (100,100,255), 5.972e24)
    mars    = Object(1.52*AU, 0, 0, 24130, 8, (212,98,17), 6.428e23)

    # Earth's Moon
    moon = Object(
        earth.x + 384400000,
        earth.y,
        0,
        earth.vy + 1022,
        3,
        (200,200,200),
        7.347e22
    )

    # Mars moons
    phobos = Object(
        mars.x + 9376000,
        mars.y,
        0,
        mars.vy + 2138,
        2,
        (150,150,150),
        1.0659e16
    )

    deimos = Object(
        mars.x + 23460000,
        mars.y,
        0,
        mars.vy + 1350,
        2,
        (180,180,180),
        1.476e15
    )

    planets = [
        sun,
        mercury, venus, earth, mars,
        moon,
        phobos, deimos,
    ]
    running = True
    while running:
        SCREEN.blit(space,(0,0))
        clock.tick(60)

        for event in pygame.event.get():
            mouse_pos = pygame.mouse.get_pos()
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    planets.append(Object((mouse_pos[0]- WIDTH/2)/SCALE , (mouse_pos[1] - HEIGTH/2)/SCALE,
                                          random.choice([-1,1])*random.randint(10,100), random.choice([-1,1])*random.randint(10000,30000),10,
                                          (random.randint(0,255),random.randint(0,255),random.randint(0,255)),
                                          1e28))
        for planet in planets:
            planet.update_pos(planets)
            planet.draw(SCREEN)

        pygame.display.update()

    pygame.quit() 

main()