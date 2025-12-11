
from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *


import math
import time
import random
# Camera-related variables

firetruck_active=False
firetruck_entered=True
fires = []



enter_distance=50
camera_dist = 475
camera_angle = -6
angle_rad = math.radians(camera_angle % 360)
cam_x = -math.sin(angle_rad) * camera_dist
cam_y = math.cos(angle_rad) * camera_dist
camera_pos = [cam_x,cam_y,500]
player_pos = [0,0,0]
look = [player_pos[0],player_pos[1],player_pos[2]]
fovY = 125  # Field of view
GRID_LENGTH = 100  # Length of grid lines
rand_var = 423
player_angle = 0
depth = 3000
movement_x = 0
movement_y = -10

player_angle = 0
bullets = []
enemies = []
alive_enemies = []
enemy_rad = 40
inflate = False
movement_speed = 10
score = 0
missed = 0
lives = 5
init_time = time.time()
cheat = False
first_person = True
spin = True
game_over = False

map_view = False
shield_toggle = False
shield_left = 10
shield_level = "".join(str('||') for i in range(int(shield_left)))
health_capacity = 10
health_left = 7
health_level = "".join(str('||') for i in range(int(health_left)))
water_range  = 300
water_capacity = 10
water_tank = 6.5
water_level = "".join(str('||') for i in range(int(water_tank)))
inventory_slot = 3
toggle_shop = False
inventory = []
inventory_idx = 0
shop_item = [['Power shot','Air support','Shield','Crowd Call'],['Inventory Slot'],["Water Capacity Increase"],['Water Range Increase']]
power_color =  [(0.4, 0.7, 1.0), (.9, 0.8, 0.2), (0.2, 1.0, 0.2), (1.0, 0.3, 0.3)]
power_price = [[100,150,50,50],[inventory_slot*100],[water_capacity*100],[water_range*5]]
fix_x,fix_y =  player_pos[0]+movement_x,player_pos[1]+movement_y
shop_slot_idx = 0
shop_slot_idx_y = 0
money = 10000
far_boundary = -1400
near_boundary = 1300
left_boundary = 1400
right_boundary = -1300
max_height = 1200
sky_color = [0.5, 0.8, 0.9]
color_list = [[0.5, 0.8, 0.9],[0.15, 0.15, 0.35]]
rain = False
rain_fall = False
details = False
shadow_modifier = 0
clouds = []
cloud_movement = .65
real_cloud = 35
cloud_number = int(real_cloud)
if details == False:
    cloud_number -= 20
break_proximity = False
break_building = None
first_gen = True
buildings = []
hydrants = []
trees = []
refill  = False
closest_hydrant = 0
pond_border = 1030
moves = []
target = None
support_power = False
locked_in = False
target_locks = []
pause = False
Civs = []
target_building = None
target_floor = None
import time,math
def draw_shop_slots():
    slot_width = 250
    slot_height = 250
    start_x = 575
    start_y = -2*depth-500
    start_z = 900
    gap = 60
    text_start = 310

    glColor3f(0, 0, .2)  # Slot background color
    for i in range(4):  # 4 slots
        if i == shop_slot_idx and shop_slot_idx_y == 0:
            glColor3f(0, 0, .1)
        else:
            glColor3f(0, 0, .35)
        x = start_x - i * (slot_width + gap)
        text_start = text_start + i * (slot_width + gap)
        z = start_z
        glBegin(GL_QUADS)
        glVertex3f(x, start_y,z)
        glVertex3f(x - slot_width, start_y,z)
        glVertex3f(x - slot_width, start_y,z-slot_height)
        glVertex3f(x,start_y,z-slot_height)

        glColor3f(power_color[i%4][0],power_color[i%4][1],power_color[i%4][2])
        glVertex3f(x-50, start_y+10,z-50)
        glVertex3f(x - slot_width+45, start_y+10,z-50)
        glVertex3f(x - slot_width+45, start_y+10,z-slot_height+50)
        glVertex3f(x-50,start_y+10,z-slot_height+50)
        glEnd()

        glBegin(GL_QUADS)
        glColor3f(0, 0, .35)
        if  i > 0:
            if i == shop_slot_idx_y:
                glColor3f(0, 0, .1)

            glVertex3f(start_x, start_y,start_z-(i)*300)
            glVertex3f(start_x - 1200, start_y,start_z-(i)*300)
            glVertex3f(start_x - 1200, start_y,start_z-((i)*300)-150)
            glVertex3f(start_x,start_y,start_z-((i)*300)-150)
        glEnd()
        if toggle_shop == True:
            draw_text(270+(i*130) ,570 , f"Power: {shop_item[0][i]}")
            draw_text(270+(i*130) ,555 , f"Price: {power_price[0][i]}")
            if i > 0:
                draw_text(435 ,510-i*125 , f"{shop_item[i][0]} (Price: {power_price[i][0]})")

class Fire:
    def __init__(self, x, y, z, fire_type='low'):
        self.x = x
        self.y = y
        self.z = z
        self.type = fire_type
        #self.particles = self.generate_flames()\
        self.life = 100 if fire_type == 'medium' else 50

    def draw(self):
        if self.life<=0:
            return
        glPushMatrix()
        glTranslatef(self.x, self.y, self.z)
        scale_factor = self.life / 100  # Shrink based on life

        if self.type == 'low':
            height = 40 * scale_factor
            radius = 20 * scale_factor
        else:
            height = 80 * scale_factor
            radius = 30 * scale_factor

        flame_color = (1.0, 0.3, 0.0)
        # 🔺 Large Flame Cone
        glColor3f(*flame_color)
        glPushMatrix()
        glRotatef(1, 1, 0, 0)  # orient cone upwards
        glutSolidCone(radius, height+40, 10, 2)
        glPopMatrix()

        # 🔴 Base Glow Sphere
        t = time.time()
        flicker_scale = 1.0 + 0.1 * math.sin(t * 10)
        r = 1.0
        g = 0.5 + 0.1 * math.sin(t * 12)  # Between 0.4 and 0.6
        b = 0.0
        glColor3f(r,g,b)
        #glColor3f(1.0, 0.6, 0.0)
        glPushMatrix()
        glScalef(flicker_scale, flicker_scale, flicker_scale)
        glutSolidSphere(radius*1.8, 8, 8)
        glPopMatrix()

        glPopMatrix()
water_droplets=[]
spraying_from_truck = False
spraying_from_player = False
player_on_lader=False

water_capacity = 10.0
water_per_droplet = 0.005
class WaterDroplet:
    def __init__(self, x, y, z, dx, dy, dz):
        self.x = x
        self.y = y
        self.z = z
        self.dx = dx
        self.dy = dy
        self.dz = dz
        self.speed = 10
        self.active = True

    def update(self):
        if not self.active:
            return
        self.x += self.dx * self.speed
        self.y += self.dy * self.speed
        self.z += self.dz * self.speed

    def draw(self):
        if not self.active:
            return
        glPushMatrix()
        glColor3f(0.4, 0.6, 1.0)  # light blue
        glTranslatef(self.x, self.y, self.z)
        glutSolidSphere(2, 6, 6)
        glPopMatrix()


class FireTruck:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.z = 20  # base height
        self.angle = 0
        self.ladder_height = 0
        self.ladder_extending = False
        self.wheel_rotation = 0
        self.angle = 0  # Facing angle (like player_angle)
        self.movement_x = 0
        self.movement_y = 0

    def draw(self):
        glPushMatrix()
        glTranslatef(self.x, self.y, self.z)
        glRotatef(self.angle, 0, 0, 1)
        glScalef(1.7,1.7,1.7)
        # Truck Rear Body
        glPushMatrix()
        glColor3f(1, 0, 0)  
        #glTranslatef(self.x - 50, self.y, self.z +50)
        glTranslatef(-50,0,50)
        glScalef(200, 100, 100) #make z 70
        glutSolidCube(1)
        glPopMatrix()

        #  Truck Front
        glPushMatrix()
        glColor3f(0.9, 0, 0)
        #glTranslatef(self.x + 70, self.y, self.z + 27)
        glTranslatef(70, 0, 27)
        glScalef(60, 80, 70)
        glutSolidCube(1)
        glPopMatrix()

        #windshield
        glPushMatrix()
        glColor3f(0.1, 0.1, 0.1) 
        #glEnable(GL_BLEND)
        #glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)

        glTranslatef(100, 0, 35)  
        glScalef(1, 60, 30)  
        glutSolidCube(1)

        #glDisable(GL_BLEND)
        glPopMatrix()

        #  Light Bar 
        glPushMatrix()
        glColor3f(0, 0, 1)
        #glTranslatef(self.x + 70, self.y, self.z + 70)
        glTranslatef(70, 0, 70)
        glScalef(20, 45, 10)
        glutSolidCube(1)
        glPopMatrix()

        #Hose 
        glPushMatrix()
        glColor3f(0.8, 0.8, 0.8)
        #glTranslatef(self.x - 0, self.y, self.z + 80)
        glTranslatef(90, 0, 80)
        glRotatef(90, 0, 1, 0)
        gluCylinder(gluNewQuadric(), 3, 3, 100, 10, 10)
        glPopMatrix()

        # 🪜 Ladder
        #if self.ladder_height > 0:
        #    glPushMatrix()
        #    glColor3f(0.75, 0.75, 0.75)
        #    glTranslatef(- 120,20,45 + self.ladder_height / 2)
        #    #glTranslatef(self.x - 120, self.y + 20, self.z + 45 + self.ladder_height / 2)
        #    glScalef(5, 20, self.ladder_height)
        #    glutSolidCube(1)
        #    glPopMatrix()
        # Ladder
        if self.ladder_height > 0:
            ladder_segments = int(self.ladder_height / 10)  # how many steps
            for i in range(ladder_segments):
                z_offset = 50 + i * 10  # height offset per rung

        # Ladder rails
                for x_offset in [-20, 20]:
                    glPushMatrix()
                    glColor3f(0.25, 0.25, 0.25)
                    glTranslatef(-120 + x_offset, 20, z_offset)
                    glScalef(3, 3, 10)
                    glutSolidCube(1)
                    glPopMatrix()

                 # horizontal bars
                glPushMatrix()
                glColor3f(0.85, 0.85, 0.85)
                glTranslatef(-120, 20, z_offset)
                glScalef(30, 10, 0.5)
                glutSolidCube(1)
                glPopMatrix()


        # Wheels 
        for dx in [-70, -20, 40, 90]:  # front to back
            for dy in [-35, 35]:  # left/right
                glPushMatrix()
                glColor3f(0.1, 0.1, 0.1)
                #glTranslatef(self.x + dx, self.y + dy, self.z - 10)
                glTranslatef(dx,dy,- 10)
                glRotatef(90, 0, 1, 0)
                glRotatef(self.wheel_rotation, 1, 0, 0)
                #glRotatef(90, 0, 1, 0)
                gluCylinder(gluNewQuadric(), 10, 10, 6, 16, 16)
                glPopMatrix()
        glPopMatrix()
    
    def update(self):
        if self.ladder_extending:
            self.ladder_height = min(self.ladder_height + 2, 700)  # Max height
        self.wheel_rotation = (self.wheel_rotation + 5) % 360


fire_truck = FireTruck(200, 200)
class Civillian:
    def __init__(self, x, y,z, movement_x=0, movement_y=0):
        self.x = x
        self.y = y
        self.z = z
        self.movement_x = movement_x
        self.movement_y = movement_y

    def update(self):
        global lives,game_over,money
        x_displacement = (player_pos[0] - self.x)
        y_displacement = (player_pos[1] - self.y)
        if abs(x_displacement) <= 200 and abs(y_displacement) <= 200:
            self.x += x_displacement/850
            self.y += y_displacement/850
        if abs(x_displacement) <= 100 and abs(y_displacement) <= 100:
            enemies.remove(self)
            money += 1000   
 


class Bullet:
    def __init__(self, x, y, movement_x, movement_y):
        self.x = x
        self.y = y
        self.movement_x = movement_x
        self.movement_y = movement_y

    def update(self):
        global enemies,enemy_rad,score,missed,game_over
        if self.x + self.movement_x <= left_boundary and self.x + self.movement_x >= right_boundary and self.y + self.movement_y <= near_boundary and self.y + self.movement_y >= far_boundary:
            for enemy in enemies:
                if self.x + self.movement_x <= (enemy.x + 40) and self.x + self.movement_x >= (enemy.x - 40) and self.y + self.movement_y <= (enemy.y+ 40) and self.y + self.movement_y >= (enemy.y - 40):
                    bullets.remove(self)
                    enemies.remove(enemy)
                    score += 1
                    print('shot',self.x + self.movement_x,self.y + self.movement_y)
                    return
            self.x += self.movement_x
            self.y += self.movement_y
        else:
            bullets.remove(self)
            missed += 1
            print("player bullet missed:",missed)
            if missed >= 10:
                game_over = True

def draw_text(x, y, text,color = [1,1,1], font=GLUT_BITMAP_HELVETICA_12):
    glColor3f(color[0],color[1],color[2])
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()

    # Set up an orthographic projection that matches window coordinates
    gluOrtho2D(0, 1000, 0, 800)  # left, right, bottom, top


    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()

    # Draw text at (x, y) in screen coordinates
    glRasterPos2f(x, y)
    for ch in text:
        glutBitmapCharacter(font, ord(ch))

    # Restore original projection and modelview matrices
    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)

class Cloud:
    def __init__(self, x, y,z, movement_x, movement_y):
        self.x = x
        self.y = y
        self.z = z
        self.movement_x = movement_x
        self.movement_y = movement_y
        self.rain_x = x
        self.rain_y = y
        self.rain_z = z
        self.rainfall = False

        self.displacement_list_x = []
        self.displacement_list_y = []
        self.scale_list_x = []
        self.scale_list_y = []
        self.scale_list_z = []
        self.rain_scale = random.randint(5,10)
        if details == False:
            self.cluster = 1
        else:
            self.cluster = random.randint(2,5)
        for i in range(int(self.cluster)):
            displacement_x = random.randint(-20,20)
            displacement_y = random.randint(-10,10)
            scale_x = random.randint(2,6)
            scale_y = random.randint(2,4)
            scale_z = random.randint(5,10)
            self.displacement_list_x.append(displacement_x)
            self.displacement_list_y.append(displacement_y)
            self.scale_list_x.append(scale_x)
            self.scale_list_y.append(scale_y)
            self.scale_list_z.append(scale_z)

            self.homing_x = 0
            self.homing_y = 0
            self.homing_z = 0

            self.dx = 0
            self.dy = 0
            self.dz = 0
            self.target_locked = False

    def draw_cloud(self):
        for i in range(int(self.cluster)):
            glPushMatrix()
            glColor3f(.85-shadow_modifier*1.2,.85-shadow_modifier*1.2,.9-shadow_modifier*1.2)
            glTranslatef(self.x+ self.displacement_list_x[i]*self.scale_list_x[i], self.y + self.displacement_list_y[i]*self.scale_list_y[i], self.z)
            glScalef(self.scale_list_x[i],self.scale_list_y[i],(self.scale_list_z[i]/10))
            glutSolidSphere(20 , 16, 16)
            glPopMatrix()
        if self.rainfall == True:
            glPushMatrix()
            glColor3f(.15,.15,.85)
            glTranslatef(self.rain_x, self.rain_y, self.rain_z)
            glScalef(1,1,self.rain_scale)
            glutSolidCube(4)
            glPopMatrix()

        if len(target_locks) > 0:

            if self.target_locked != True:
                self.rain_x = self.x
                self.rain_y = self.y
                self.rain_z = self.z

                self.dx = target_locks[0][0] -self.rain_x
                self.dy = target_locks[0][1] -self.rain_y
                self.dz = target_locks[0][2] -self.rain_z

                length = math.sqrt(self.dx**2+self.dy**2+self.dz**2)
                self.homing_x = self.dx/500
                self.homing_y = self.dy/500
                self.homing_z = self.dz/500
                print(self.homing_x,self.homing_y,self.homing_z)
                self.target_locked = True

            glPushMatrix()
            if self.dy != 0:
                angle = math.degrees(math.atan(self.dz/self.dy))
                glTranslatef(self.rain_x, self.rain_y, self.rain_z)
                glRotatef(90+angle,self.rain_x,0,0)
                angle = math.degrees(math.atan(self.dx/self.dy))
                glRotatef(-angle,0,self.rain_y,0)
            elif self.dx != 0:
                angle = math.degrees(math.atan(self.dz/self.dx))
                glTranslatef(self.rain_x, self.rain_y, self.rain_z)
                glRotatef(90-angle,0,self.rain_y,0)

            glColor3f(.15,.15,.85)
            glScalef(1,1,1)
            glutSolidCube(4)
            glPopMatrix()

    def update(self):
        global clouds,target_locks,target_floor,target_building
        if len(target_locks) <= 0:
            if self.x + self.movement_x <= left_boundary+150 and self.x + self.movement_x >= right_boundary-150 and self.y + self.movement_y <= near_boundary+150 and self.y + self.movement_y >= far_boundary-150:
                self.x += self.movement_x
                self.y += self.movement_y
            else:
                clouds.remove(self)
            if rain_fall == True:
                self.rainfall = True
            if self.rainfall == True:
                if self.rain_z >= 0:
                    self.rain_z -= self.movement_x*20
                elif rain == False:
                    self.rainfall = False
                else:
                    self.rain_x = self.x
                    self.rain_y = self.y
                    self.rain_z = self.z

        elif self.target_locked == True:
            if abs(int(self.rain_x)- int(target_locks[0][0])) >= 1:
                print(int(self.rain_x),(target_locks[0]))

                self.rain_x += self.homing_x
                self.rain_y += self.homing_y
                self.rain_z += self.homing_z
                if target_building != None:
                    if abs(int(self.rain_x -target_building.x)) <= (target_building.size-target_floor*25)/2 and abs(int(self.rain_y - target_building.y)) <= (target_building.size-target_floor*25)/2:
                        if abs(int(self.rain_z - (target_floor+1)*target_building.size )) <= target_building.size/2:
                            print("x:",self.rain_x,target_building.x,"z:",self.rain_z,target_floor,'y:',self.rain_y,target_building.y)
                            target_building.health_list[target_floor] = min(target_building.health_list[target_floor]+5,100)
                            self.rain_x = self.x
                            self.rain_y = self.y
                            self.rain_z = self.z                            
                            if target_building.health_list[target_floor] >= 100:
                                target_building.health_list[target_floor] = 100
                                self.target_locked = False
                                target_locks.pop(0)
                                target_building = None
                                target_floor = None                
            else:
                self.rain_x = self.x
                self.rain_y = self.y
                self.rain_z = self.z

class Building:
    def __init__(self, x, y,floors = 1,size = 200,breakable = False,color = [.15,.2,.2]):

        self.x = x
        self.y = y
        self.breakable = breakable
        if self.breakable == True:
            self.floors =  1
        else:
            self.floors = floors
        self.health_list = [70 for i in range(floors)]
        self.size = size
        self.fire_list = [False for i in range(floors)]

        self.color = color
        if self.breakable ==True:
            self.durability = 100

    def draw_floor(self):

            for i in range(self.floors):
            #Window
                if details == True:

                    #glPushMatrix()
                    #glColor3f(.45-shadow_modifier,.55-shadow_modifier,.65-shadow_modifier)
                    #glTranslatef(self.x,self.y,(self.size/2) + (self.size*i))
                    #glScalef(self.size/3,self.size+25,self.size/3)
                    #glutSolidCube(1)
                    #glPopMatrix()

                    glPushMatrix()
                    glColor3f(.45,.55,.65)
                    glTranslatef(self.x,self.y,(self.size/2) + (self.size*i))
                    glScalef(self.size+25,self.size/3,self.size/3)
                    glutSolidCube(1)
                    glPopMatrix()

                #roof
                    glPushMatrix()
                    glColor3f(.1-shadow_modifier*.1,.1-shadow_modifier*.1,.1-shadow_modifier*.1)
                    glTranslatef(self.x,self.y,(self.size-10) + (self.size*i))
                    glScalef(self.size+20,self.size+20,20)
                    glutSolidCube(1)
                    glPopMatrix()

                #Wall
                if self.breakable  == False:
                    glPushMatrix()
                    glColor3f(self.color[0]-shadow_modifier*.15+(1-(self.health_list[i]/100)),self.color[1]-shadow_modifier*.15,self.color[2]-shadow_modifier*.15)
                    glTranslatef(self.x,self.y,(self.size/2) + (self.size*i))
                    glScalef(self.size-i*25,self.size-i*25,self.size)
                    glutSolidCube(1)
                    glPopMatrix()
                else:
                    glPushMatrix()
                    glColor3f(self.color[0]-shadow_modifier*.15+(1-(self.health_list[i]/100))+.2+(1-(self.durability/100)),
                            .2+self.color[1]-shadow_modifier*.15+(1-(self.durability/100))
                            ,self.color[2]-shadow_modifier*.15+.15+(1-(self.durability/100)))
                    glTranslatef(self.x,self.y,(self.size/2) + (self.size*i))
                    glScalef(self.size,self.size,self.size)
                    glutSolidCube(1)
                    glPopMatrix()
class hydrant:
    def __init__(self,x,y,z=40):
        self.x = x
        self.y = y
        self.z = z
    def draw_hydrant(self):

        glPushMatrix()
        glColor3f(1.0, 0.0, 0.0)
        glTranslatef(self.x,self.y, 5)
        gluCylinder(gluNewQuadric(), 15, 15, 50, 16, 16)  # radius, height, slices, stacks
        glPopMatrix()

        #cap
        glPushMatrix()
        glColor3f(0.5, 0.0, 0.0)
        glTranslatef(self.x,self.y, 48)
        glutSolidSphere(17, 16, 16)
        glPopMatrix()

        if details == True:
            glPushMatrix()
            glColor3f(.8, 0.0, 0.0)
            glTranslatef(self.x-20,self.y, 35)
            glRotatef(90, 0, 1, 0)
            glutSolidCylinder(6, 40, 12, 12)
            glPopMatrix()

class SakuraTree:
    def __init__(self, x, y, trunk_height=225, trunk_radius=28 ):
        self.x = x
        self.y = y
        self.z = trunk_height
        self.petal_x = self.x
        self.petal_y = self.y
        self.trunk_height = trunk_height
        self.trunk_radius = trunk_radius
        self.clusters = random.randint(4,7)
        self.petal_z = [self.z for i in range(self.clusters)]

        self.displacement_list_x = []
        self.displacement_list_y = []
        self.displacement_list_z = []
        self.scale_list_x = []
        self.scale_list_y = []
        self.scale_list_z = []
        self.trunk_chunk = trunk_height/self.clusters


        for i in range(int(self.clusters)):
            displacement_x = random.randint(-10,10)
            displacement_y = random.randint(-10,10)
            displacement_z = random.randint(0,10)
            scale_x = random.randint(4,6)
            scale_y = random.randint(4,6)
            scale_z = random.randint(3,5)
            self.displacement_list_x.append(displacement_x)
            self.displacement_list_y.append(displacement_y)
            self.displacement_list_z.append(displacement_z)
            self.scale_list_x.append(scale_x)
            self.scale_list_y.append(scale_y)
            self.scale_list_z.append(scale_z)
    def draw_sakura(self):

        #trunk
        glPushMatrix()
        glColor3f(0.4-shadow_modifier*.2, 0.26-shadow_modifier*.2, 0.13-shadow_modifier*.2)
        glTranslatef(self.x, self.y, self.trunk_height/2)
        glScalef(self.trunk_radius, self.trunk_radius, self.trunk_height)
        glutSolidCube(1)
        glPopMatrix()

        #leaf
        glColor3f(1, .6,.8)
        for i in range(int(self.clusters)):
            glPushMatrix()
            #glColor3f(.85-shadow_modifier*1.2,.85-shadow_modifier*1.2,.9-shadow_modifier*1.2)
            glTranslatef(self.x+ self.displacement_list_x[i]*self.scale_list_x[i], self.y + self.displacement_list_y[i]*self.scale_list_y[i], self.z+self.displacement_list_z[i] )
            glScalef(self.scale_list_x[i],self.scale_list_y[i],(self.scale_list_z[i]))
            glutSolidSphere(20 , 16, 16)
            glPopMatrix()

            if details == True:
                glPushMatrix()
                glColor3f(1,.6,.8)
                glTranslatef(self.petal_x+self.displacement_list_x[i]*self.scale_list_x[i]*2, self.petal_y+self.displacement_list_y[i]*self.scale_list_y[i]*2, self.petal_z[i]+self.displacement_list_z[i]*self.scale_list_z[i])
                glScalef(1,1,1)
                glutSolidCube(8)
                glPopMatrix()

                glPushMatrix()
                glColor3f(1,.6,.8)
                glTranslatef(self.petal_x+self.displacement_list_y[i]*self.scale_list_x[i]*2, self.petal_y+self.displacement_list_x[i]*self.scale_list_y[i]*2,0)
                glScalef(1,1,1)
                glutSolidCube(6)
                glPopMatrix()

    def update(self):

        for i in range(self.clusters):
           if self.petal_z[i] >= 0:
             self.petal_z[i] -= random.randint(2,6)/10
           else:
             self.petal_z[i] = self.z+self.displacement_list_z[i]*self.scale_list_z[i]

class Movement_test:
    def __init__(self,x1,y1,z1,x2,y2,z2):
        self.x1 = x1
        self.y1 = y1
        self.x2 = x2
        self.y2 = y2
        self.z1 = z1
        self.z2 = z2

        self.x = x1
        self.y = y1
        self.z = z1

        self.dx = x2-x1
        self.dy = y2 - y1
        self.dz = z2-z1

        length = math.sqrt(self.dx**2+self.dy**2+self.dz**2)
        self.dx /= length
        self.dy /= length
        self.dz /= length

    def draw(self):


        glPushMatrix()
        glColor3f(1,0,0)
        glTranslatef(self.x2, self.y2, self.z2)
        glScalef(100,100,100)
        glutSolidCube(1)
        glPopMatrix()

        glPushMatrix()
        glColor3f(0,0,1)
        if self.dy != 0:
            angle = math.degrees(math.atan(self.dz/self.dy))
            print(angle)  # dot product of (0,0,1) and (dx,dy,dz) = dz
            glTranslatef(self.x, self.y, self.z)
            glRotatef(90+angle,self.x,0,0)
            angle = math.degrees(math.atan(self.dx/self.dy))
            glRotatef(-angle,0,self.y,0)
        elif self.dx != 0:
            angle = math.degrees(math.atan(self.dz/self.dx))
            glTranslatef(self.x, self.y, self.z)
            glRotatef(90-angle,0,self.y,0)

        # Scale and draw your object, e.g., a cylinder

        glScalef(25,25,100)
        glutSolidCube(1)
        glPopMatrix()

    def update(self):

        self.x += self.dx
        self.y += self.dy
        self.z += self.dz

class Target:
    def __init__(self,x= player_pos[0],y = player_pos[1] ,z = player_pos[2]):
        self.x = x
        self.y = y
        self.z = z+250

    def draw_target(self):

        glPushMatrix()
        glColor3f(1,0,0)
        glTranslatef(self.x, self.y, self.z)
        glutSolidCube(10)
        glPopMatrix()

def draw_shapes():
    global player_pos,player_angle,firetruck_active,fires,water_droplets
    for fire in fires:
        fire.draw()
    for droplet in water_droplets:
        droplet.draw()

    if firetruck_active==False: #means player will render
        glPushMatrix()  # Save the current matrix statewi w
        glColor3f(0-shadow_modifier, .25-shadow_modifier, 0-shadow_modifier)
        #glTranslatef(player_pos[0], player_pos[1], 30)
        glTranslatef(player_pos[0], player_pos[1], player_pos[2])
        glScalef(1.5,1,3)
        if game_over == True:
            glRotatef(-90,1,0,0)

        glRotatef(player_angle,0,0,1)
        glutSolidCube(35)

        glPopMatrix()
        glPushMatrix()  # Save the current matrix state
        glColor3f(0-shadow_modifier, 0-shadow_modifier, 0-shadow_modifier)
        #glTranslatef(player_pos[0], player_pos[1], 100)
        glTranslatef(player_pos[0], player_pos[1], player_pos[2]+70)
        if game_over == True:
            glRotatef(-90,1,0,0)
            glTranslatef(0,100,100)
        gluSphere(gluNewQuadric(), 18, 10, 10)
        glColor3f(.6-shadow_modifier, .6-shadow_modifier, .6-shadow_modifier)
        glTranslatef(0, 0, -25)
        glRotatef(player_angle,0,0,1)
        glRotatef(90,1,0,0)
        gluCylinder(gluNewQuadric(), 25, 12, 90, 10, 10)  # parameters are: quadric, base radius, top radius, height, slices, stacks
        glPopMatrix()

    if game_over == False:
        for bullet in bullets[:]:
            glPushMatrix()
            glColor3f(1-shadow_modifier, 0, 0)
            glTranslatef(bullet.x, bullet.y, 0)
            #print(bullets.index(bullet))
            glutSolidCube(10)
            glPopMatrix()

        for enemy in enemies[:]:
            glPushMatrix()
            glTranslatef(enemy.x, enemy.y, enemy.z)
            glColor3f(1-shadow_modifier, 1-shadow_modifier, 0)
            gluSphere(gluNewQuadric(), 40, 10, 10)
            glTranslatef(0, 0, 36)
            glColor3f(0, 0, 0)
            gluSphere(gluNewQuadric(), 15, 10, 10)
            glPopMatrix()
        for cloud in clouds[:]:
            cloud.draw_cloud()
        for building in buildings[:]:
            building.draw_floor()
        for hydrant in hydrants[:]:
            hydrant.draw_hydrant()
        for tree in trees[:]:
            tree.draw_sakura()
        if support_power == True and target != None:
            target.draw_target()
        fire_truck.draw()

 # Restore the previous matrix state

def is_colliding(x, y, size=60):
    for building in buildings:
        b_size = building.size
        if abs(x - building.x) < (b_size / 2 + size / 2) and abs(y - building.y) < (b_size / 2 + size / 2):
            return True
    return False
def keyboardListener(key, x, y):
    global camera_dist, camera_angle, angle_rad, cam_x, cam_y, camera_pos
    global player_pos, look, fovY, rand_var, player_angle
    global movement_x, movement_y, bullets, enemies, enemy_rad, inflate
    global movement_speed, score, missed, lives, init_time, cheat
    global first_person, spin, game_over, fix_x, fix_y, toggle_shop, inventory,money
    global inventory_slot,water_capacity,rain,water_range,details,water_level,inventory_idx,water_tank
    global break_proximity,shield_left,shield_toggle,health_left,health_level,support_power,target,locked_in
    global target_locks,support_power, firetruck_active,firetruck_entered,fires,buildings
    global spraying_from_player,spraying_from_truck,player_on_lader,target_building,target_floor
    """
    Handles keyboard inputs for player movement, gun rotation, camera updates, and cheat mode toggles.
    """
    if key == b'U':
        player_pos[2]+=10
        print("Moving up:", player_pos)
    if key == b'D':
        player_pos[2]-=10
        print("Moving DOWN:", player_pos)
    if key == b'Q':
        spraying_from_truck=not spraying_from_truck
    if key == b'A':
        spraying_from_player = not spraying_from_player
    if key == b'Z':
        player_on_ladder = False
        player_pos[0] = fire_truck.x + 60
        player_pos[1] = fire_truck.y
        player_pos[2] = fire_truck.z + 5

    if not firetruck_active:
        dx = player_pos[0] - fire_truck.x
        dy = player_pos[1] - fire_truck.y
        distance = (dx**2 + dy**2) ** 0.5
        #if key == b'i' and distance < 60:
    if key == b'X':
        player_on_ladder = True

    if key == b'M':
        for _ in range(5):
            building=random.choice(buildings)
            x = building.x + random.randint(-building.size // 3, building.size // 3)
            y = building.y + random.randint(-building.size // 3, building.size // 3)
            if building.breakable:
                floor = 0
            else:
                floor = random.randint(0, building.floors - 1)
            z = random.choice([(building.size * floor+10),0])

            fire_type = random.choice(['low', 'medium'])
            fires.append(Fire(x, y, z, fire_type))
            building.fire_list[floor] = True
    angle_rad = math.radians(player_angle % 360)
    # # Move forward (W key)
    if game_over == False and firetruck_active == True:
        #firetruck movement
        #######################
        #exit key
        if firetruck_active and key == b'E':
            firetruck_active = False
            firetruck_entered = False
            player_pos[0] = fire_truck.x + 60
            player_pos[1] = fire_truck.y
            player_pos[2] = fire_truck.z + 5  # slightly above ground
        #
        if key == b'w':
            angle_rad = math.radians(fire_truck.angle % 360)
            fire_truck.movement_x = math.cos(angle_rad) * movement_speed
            fire_truck.movement_y = math.sin(angle_rad) * movement_speed
            next_x=fire_truck.x+fire_truck.movement_x
            next_y=fire_truck.y+fire_truck.movement_y
            if not is_colliding(next_x,next_y,size=400):
                    fire_truck.x=next_x
                    fire_truck.y=next_y
        if key == b's':
            angle_rad = math.radians(fire_truck.angle % 360)
            fire_truck.movement_x = math.cos(angle_rad) * movement_speed
            fire_truck.movement_y = math.sin(angle_rad) * movement_speed
            next_x=fire_truck.x-fire_truck.movement_x
            next_y=fire_truck.y-fire_truck.movement_y
            if not is_colliding(next_x,next_y,size=400):
                    fire_truck.x=next_x
                    fire_truck.y=next_y

        if key == b'a':
            fire_truck.angle += 5

        if key == b'd':
            fire_truck.angle -= 5
        #######################
        #firetruck ladder
        if key == b'L':
            #fire_truck.ladder_extending = True
            fire_truck.ladder_height+=20
        if key == b'l':
            #fire_truck.ladder_extending = True
            fire_truck.ladder_height-=20
    else:
        if key == b'w':
            if support_power == True and target != None:
                target.y -= 10
            else:
                movement_x = math.sin(angle_rad) * movement_speed
                movement_y = -math.cos(angle_rad) * movement_speed
                if player_pos[0] + movement_x <= left_boundary and player_pos[0] + movement_x >= right_boundary:
                    collission = False 
                    for building in buildings[:]:
                        if abs((player_pos[0] + movement_x) - (building.x)) <= (building.size/2)+50 and abs((player_pos[1] + movement_y) - (building.y)) <= (building.size/2)+50:
                            collission = True
                            break
                    if collission == False:    
                        player_pos[1] += movement_y
                        player_pos[0] += movement_x
        if key == b's':
            if support_power == True and target != None:
                target.y += 10
            else:
                movement_x = math.sin(angle_rad) * movement_speed
                movement_y = -math.cos(angle_rad) * movement_speed
                if player_pos[0] - movement_x <= left_boundary and player_pos[0] - movement_x >= right_boundary:
                    collission = False 
                    for building in buildings[:]:
                        if abs((player_pos[0] - movement_x) - (building.x)) <= (building.size/2)+20 and abs((player_pos[1] - movement_y) - (building.y)) <= (building.size/2)+20:
                            collission = True
                            break
                    if collission == False:    
                        player_pos[1] -= movement_y
                        player_pos[0] -= movement_x

        # # Rotate left 
        if key == b'a':
            if support_power == True and target != None:
                target.x += 10
            else:
                player_angle += 5
                angle_rad = math.radians(player_angle % 360)
                movement_x = math.sin(angle_rad) * movement_speed
                movement_y = -math.cos(angle_rad) * movement_speed
        # # Rotate  right 
        if key == b'd':
            if support_power == True and target != None:
                target.x -= 10
            else:
                player_angle -= 5
                angle_rad = math.radians(player_angle % 360)
                movement_x = math.sin(angle_rad) * movement_speed
                movement_y = -math.cos(angle_rad) * movement_speed
        if key == b'q':
            if support_power == True and target != None:
                target.z += 10
            else:
                camera_dist += 5
                angle_rad = math.radians(camera_angle % 360)
                cam_x = -math.sin(angle_rad) * camera_dist
                cam_y = math.cos(angle_rad) * camera_dist
                camera_pos[0] = cam_x
                camera_pos[1] = cam_y

        if key == b'e':
            if support_power == True and target != None:
                target.z -= 10
            else:
                camera_dist -= 5
                angle_rad = math.radians(camera_angle % 360)
                cam_x = -math.sin(angle_rad) * camera_dist
                cam_y = math.cos(angle_rad) * camera_dist
                camera_pos[0] = cam_x
                camera_pos[1] = cam_y



        # # Toggle cheat mode (C key)
        if key == b'c':
            cheat = not cheat

        # # Toggle cheat vision (V key)
        if key == b'v':
            spin = not spin
        if key == b't':
            toggle_shop = not toggle_shop
        if key == b' ':
            if toggle_shop == True:
                if shop_slot_idx_y == 0:
                    item = shop_slot_idx
                    if money >= power_price[shop_slot_idx_y][shop_slot_idx]:
                        if len(inventory) < inventory_slot:
                            money -= power_price[shop_slot_idx_y][shop_slot_idx]
                            inventory.append(shop_item[0][item])
                            print(shop_item[0][item],"Bought")
                        else:
                            print("Inventory slot full")
                    else:
                        print("Not Enough Money")
                else:
                    if money >= power_price[shop_slot_idx_y][0]:
                        money -= power_price[shop_slot_idx_y][shop_slot_idx]
                        print(shop_item[shop_slot_idx_y][0],"Bought")
                        if shop_slot_idx_y == 1:
                            inventory_slot += 1
                            power_price[shop_slot_idx_y][0] = inventory_slot*100
                        elif shop_slot_idx_y == 2:
                            water_capacity += 10
                            power_price[shop_slot_idx_y][0] = water_capacity*100
                            water_tank = water_capacity
                            water_level = "".join(str('||') for i in range(water_capacity))
                        else:
                            water_range += 100
                            power_price[shop_slot_idx_y][0] = water_range*5
                    else:
                        print("Not Enough Money")
            elif support_power == True and target != None:
                if len(target_locks) <= 0:
                    target_locks.append([target.x,target.y,target.z])
                    for building in buildings:
                        if abs(int(target.x) - int(building.x)) <= building.size/2 and abs(int(target.y) - int(building.y)) <= building.size/2 and target.z <= building.size*building.floors:
                            target_building = building
                            target_floor = int(target.z/building.size)
                    locked_in = True
                    target = None
                    support_power = False 
            else:
                rain = not rain
        if key == b"p":
            details = not details
        if key == b"x":
            if len(inventory) > 0:
                inventory_idx = (inventory_idx+1)%len(inventory)
        if key == b"f":
            if refill == True:
                if water_tank < water_capacity and player_pos[0] >= (pond_border-50) and player_pos[1] <= -(pond_border-50) :
                    health_left = health_capacity
                    water_tank = water_capacity
                    water_level = "".join(str('||') for i in range(int(water_tank)))
                    health_level = "".join(str('||') for i in range(int(health_left)))

                elif water_tank < water_capacity:
                    water_tank += .2
                    water_level = "".join(str('||') for i in range(int(water_tank)))

        if key == b"z":
            if break_proximity == True:
                break_building.durability -= 10
                if break_building.durability <= 0:
                    buildings.remove(break_building)
                    break_proximity = False

        if key == b"b":
            if len(inventory) >= 1:   
                if inventory[inventory_idx] == 'Shield':
                    shield_toggle = True
                    shield_left = 10
                    print(inventory_idx,len(inventory))
                    inventory.pop(inventory_idx)
                    if len(inventory) != 0:
                        inventory_idx = (inventory_idx)%(len(inventory))
                    print(inventory_idx,len(inventory))  
                elif inventory[inventory_idx] == 'Power shot':
                    pass
                elif inventory[inventory_idx] == 'Air support':
                    support_power = True
                    #print(inventory_idx,len(inventory))
                    inventory.pop(inventory_idx)
                    if len(inventory) != 0:
                        inventory_idx = (inventory_idx)%(len(inventory)) 
                    #print(inventory_idx,len(inventory))
                elif inventory[inventory_idx] == 'Crowd Call':
                    for civs in enemies[:]:
                        #print(player_pos[0],player_pos[1],player_pos[2])
                        rand = random.choice([1,-1])
                        civs.x = player_pos[0]+190*rand
                        rand = random.choice([1,-1])
                        civs.y = player_pos[1]+190*rand
                        civs.z = player_pos[2]+12
                    print(len(inventory),inventory)
                    inventory.pop(inventory_idx)
                    if len(inventory) != 0:
                        inventory_idx = (inventory_idx)%(len(inventory))                         
                        
                        #print(civs.x,civs.y,civs.z)



    # # Reset the game if R key is pressed
    if key == b'r':
        game_over = not game_over
        camera_dist = 475
        camera_angle = -6
        angle_rad = math.radians(camera_angle % 360)
        cam_x = -math.sin(angle_rad) * camera_dist
        cam_y = math.cos(angle_rad) * camera_dist
        camera_pos = [cam_x,cam_y,500]
        player_pos = [50,50,0]
        look = [player_pos[0],player_pos[1],player_pos[2]]
        fovY = 125  # Field of view
        GRID_LENGTH = 100  # Length of grid lines
        rand_var = 423
        player_angle = 0

        movement_x = 0
        movement_y = -10

        player_angle = 0
        bullets = []
        enemies = []
        enemy_rad = 40
        inflate = False
        movement_speed = 10
        score = 0
        missed = 0
        lives = 5
        init_time = time.time()
        cheat = False
        first_person = False
        spin = True
        game_over = False
        fix_x,fix_y =  player_pos[0]+movement_x,player_pos[1]+movement_y


def specialKeyListener(key, x, y):
    """
    Handles special key inputs (arrow keys) for adjusting the camera angle and height.
    """
    global camera_pos ,camera_angle,shop_slot_idx,shop_slot_idx_y
    x, y, z = camera_pos
    # Move camera up (UP arrow key)
    if game_over == False:
        if key == GLUT_KEY_UP:

            if toggle_shop == True:
                shop_slot_idx_y = (shop_slot_idx_y-1)%4
                shop_slot_idx = 0
            else:
                z += 10
        # # Move camera down (DOWN arrow key)
        if key == GLUT_KEY_DOWN:

            if toggle_shop == True:
                shop_slot_idx_y = (shop_slot_idx_y+1)%4
                shop_slot_idx = 0
            else:
                z -= 10
        # moving camera left (LEFT arrow key)
        if key == GLUT_KEY_LEFT:
            if toggle_shop == True:
                shop_slot_idx = (shop_slot_idx-1)%len(power_price[shop_slot_idx_y])
            camera_angle -= 1
            angle_rad = math.radians(camera_angle % 360)
            cam_x = -math.sin(angle_rad) * camera_dist
            cam_y = math.cos(angle_rad) * camera_dist
            x = cam_x
            y = cam_y
        # moving camera right (RIGHT arrow key)
        if key == GLUT_KEY_RIGHT:
            if toggle_shop == True:
                shop_slot_idx = (shop_slot_idx+1)%len(power_price[shop_slot_idx_y])

            camera_angle += 1
            angle_rad = math.radians(camera_angle % 360)
            cam_x = -math.sin(angle_rad) * camera_dist
            cam_y = math.cos(angle_rad) * camera_dist
            x = cam_x
            y = cam_y
        camera_pos = [x, y, z]


def mouseListener(button, state, x, y):
    global first_person
    """
    Handles mouse inputs for firing bullets (left click) and toggling camera mode (right click).
    """
         # Left mouse button fires a bullet
    if game_over == False:
        #if button == GLUT_LEFT_BUTTON and state == GLUT_DOWN:
         #   angle_rad = math.radians(player_angle % 360)
          #  pos_x = player_pos[0] + math.sin(angle_rad) * 90
           # pos_y = player_pos[1] - math.cos(angle_rad) * 90

            #new_bullet = Bullet(pos_x,pos_y,movement_x*.075,movement_y*.075)
            #print(x,y)
            #bullets.append(new_bullet)


            # # Right mouse button toggles camera tracking mode
        if button == GLUT_RIGHT_BUTTON and state == GLUT_DOWN:
            first_person = not first_person


def setupCamera():
    global fix_y,fix_x
    """
    Configures the camera's projection and view settings.
    Uses a perspective projection and positions the camera to look at the target.
    """
    glMatrixMode(GL_PROJECTION)  # Switch to projection matrix mode
    glLoadIdentity()  # Reset the projection matrix
    # Set up a perspective projection (field of view, aspect ratio, near clip, far clip)
    gluPerspective(fovY, 1.25, 0.1, depth) # Think why aspect ration is 1.25?
    glMatrixMode(GL_MODELVIEW)  # Switch to model-view matrix mode
    glLoadIdentity()  # Reset the model-view matrix

    # Extract camera position and look-at target
    x, y, z = camera_pos
    # Position the camera and set its orientation
    if toggle_shop == True:
        gluLookAt(0, -2*depth, 550,  # Camera position
        0,-2*depth-500, 550,  # Look-at target
        0, 0, 100)  # Up vector (z-axis)

    elif support_power == True and target != None:
        gluLookAt(target.x+100, target.y + 100, target.z+25,  # Camera position
        target.x,target.y, target.z,  # Look-at target
        0, 0, 100)  # Up vector (z-axis)

    else:
        if first_person == False or game_over == True:
            gluLookAt(x, y, z,  # Camera position
                    look[0],look[1], look[2],  # Look-at target
                    0, 0, 100)  # Up vector (z-axis)
        else:
            #discard this one
            if spin == True:
                fix_x,fix_y =  player_pos[0]+movement_x,player_pos[1]+movement_y
                gluLookAt(player_pos[0], player_pos[1], player_pos[2]+150,  # Camera position
                        player_pos[0]+movement_x,player_pos[1]+movement_y, 150,  # Look-at target
                        0, 0, 100)
            else:
                gluLookAt(player_pos[0], player_pos[1], player_pos[2]+150,  # Camera position
                        fix_x,fix_y, 150,  # Look-at target
                        0, 0, 100)


def idle():
    global movement_x,movement_y,bullets,init_time,player_angle,enemies,enemy_rad,inflate,alive_enemies
    global sky_color,shadow_modifier,first_gen,real_cloud,first_gen,cloud_number,rain_fall,refill,closest_hydrant
    global break_proximity,break_building,shield_level,shield_left,shield_toggle,move,target,firetruck_active,firetruck_entered,enter_distance
    global spraying_from_truck,spraying_from_player,water_droplets,player_on_lader,water_capacity,water_per_droplet,water_level,water_tank
    """
    Idle function that runs continuously:
    - Triggers screen redraw for real-time updates.
    """
    for move in moves:
        move.update()
    # Ensure the screen updates with the latest changes
    current_time = time.time()
    #print(current_time)

    # firetruck
    if not firetruck_active:
        dx = player_pos[0] - fire_truck.x
        dy = player_pos[1] - fire_truck.y
        distance = math.sqrt(dx * dx + dy * dy)

        if distance < enter_distance:
            firetruck_active = True
            firetruck_entered = True
            # Optional: Hide player or stop player update
    if spraying_from_truck and water_tank>0:
    # Hose direction: facing forward from truck
        angle_rad = math.radians(fire_truck.angle)
        dx = math.cos(angle_rad)
        dy = math.sin(angle_rad)
        dz = 0.1                                
        water_droplets.append(WaterDroplet(fire_truck.x + 100 * dx, fire_truck.y + 100 * dy, fire_truck.z + 60,dx, dy, dz))
        water_tank-=water_per_droplet
        water_level = "".join(str('||') for i in range(int(water_tank)))
    if spraying_from_player and water_tank>0:
        angle_rad = math.radians(player_angle+270)  # assume player has angle too
        dx = math.cos(angle_rad)
        dy = math.sin(angle_rad)
        dz = 0
        water_droplets.append(WaterDroplet(player_pos[0], player_pos[1], player_pos[2] + 10,dx, dy, dz))
        water_tank-=water_per_droplet
        water_level = "".join(str('||') for i in range(int(water_tank)))
    for droplet in water_droplets:
        droplet.update()
        for fire in fires:
            if fire.life > 0:
                dist = ((droplet.x - fire.x)**2 + (droplet.y - fire.y)**2 + (droplet.z - fire.z)**2)**0.5
                if dist < 20:
                    fire.life -= 1
                    droplet.active = False
    #if player_on_lader:
    #    player_pos[0] = fire_truck.x
    #    player_pos[1] = fire_truck.y + 20  # slight Y-offset for position on ladder
    #    player_pos[2] = fire_truck.z + 45 + fire_truck.ladder_height  # move upward with ladder


    if game_over == False:
        for bullet in bullets[:]:
            bullet.update()
        for enemy in enemies[:]:
            enemy.update()
        for cloud in clouds[:]:
            cloud.update()
        if details == True:
            for tree in trees[:]:
                tree.update()

        if inflate == True:
            if enemy_rad <= 40:
                enemy_rad += .05
            else:
                inflate = not inflate
        else:
            if enemy_rad >= 15:
                enemy_rad -= .05
            else:
                inflate = not inflate

        if len(enemies) < 2:
            en_pos_x = random.randint(right_boundary,left_boundary)
            en_pos_y = random.randint(far_boundary,near_boundary)
            new_en = Civillian(en_pos_x,en_pos_y,0,0)
            enemies.append(new_en)
            #alive_enemies.append(new_en)

        #CLOUD GENERATION
        if len(clouds) < cloud_number:
            if first_gen == True:
                en_pos_x = random.randint(right_boundary,left_boundary)
            else:
                en_pos_x = random.randint(right_boundary-149,right_boundary)
            en_pos_y = random.randint(far_boundary,near_boundary)
            en_pos_z = random.randint(max_height-400,max_height-200)
            speed = random.randint(4,7)
            new_cloud = Cloud(en_pos_x,en_pos_y,en_pos_z,speed/10,0)
            clouds.append(new_cloud)
        else:
            first_gen = False
        if cloud_number < len(clouds):
            clouds.remove(clouds[-1])
            clouds.remove(clouds[-1])

        if cheat == True:
            player_angle += 1.5
            angle_rad = math.radians(player_angle % 360)
            movement_x = math.sin(angle_rad) * movement_speed
            movement_y = -math.cos(angle_rad) * movement_speed
            pos_x = player_pos[0] + math.sin(angle_rad) * 90
            pos_y = player_pos[1] - math.cos(angle_rad) * 90
            counter = 0
            temp_x = movement_x
            #print(test_x)
            temp_y = movement_y
            test_x = (player_pos[0] + math.sin(angle_rad) * 90)
            test_y = (player_pos[1] - math.cos(angle_rad) * 90)
            loop = True
            while (test_x >= right_boundary and test_x <= left_boundary and test_y >= right_boundary and test_y <= near_boundary and loop == True):
                test_y += temp_y
                #print(counter)
                test_x += temp_x
                counter += 1
                #print(f'{test_x}*{counter}={test_x*counter}')
                for enemy in alive_enemies[:]:
                    if test_x < (enemy.x + 35) and test_x > (enemy.x - 35) and test_y < (enemy.y+ 35) and test_y > (enemy.y - 35)  :
                        print(test_x,enemy.x,test_y,enemy.y)
                        print((player_pos[1] - math.cos(angle_rad) * 90)+(temp_x*counter-1))
                        print(pos_x,(player_pos[0] - math.cos(angle_rad) * 90))

                        new_bullet = Bullet(pos_x,pos_y,temp_x,temp_y)
                        bullets.append(new_bullet)
                        #print(len(alive_enemies),len(enemies))
                        alive_enemies.remove(enemy)
                        #print(len(alive_enemies),len(enemies))
                        break
        #RAIN (CHEAT)
        if rain == True and round(sky_color[2],2) != color_list[1][2] :
            #print(sky_color[2],color_list[1][2])
            shadow_modifier += .002
            sky_color[0] -= .002
            sky_color[1] -= .002
            sky_color[2] -= .002
            if details == False:
                cloud_number += 1
            else:
                cloud_number += 4
            first_gen = True

        elif rain == True and round(sky_color[2],2) == color_list[1][2] :
            rain_fall = True

        if rain == False and round(sky_color[2],3) != color_list[0][2] :
            shadow_modifier -= .002
            sky_color[0] += .002
            sky_color[1] += .002
            sky_color[2] += .002
            if details == False:
                cloud_number -= 1
            else:
                cloud_number -= 4
        if rain == False and round(sky_color[2],3) == color_list[0][2] :
            rain_fall = False

        #distance to hydrant
        distance_list = []
        for hydrant in hydrants[:]:
            distance = math.sqrt((player_pos[0] - hydrant.x)**2 + (player_pos[1] - hydrant.y)**2 + (player_pos[2] - hydrant.z)**2)
            distance_list.append(distance)
            if distance <= 110 or (player_pos[0] >= (pond_border-50) and player_pos[1] <= -(pond_border-50)) :
                refill = True
                break
            else:
                refill = False
        closest_hydrant = min(distance_list)

        #BREAKABLE BUILDING
        for building in buildings[:]:
            if building.breakable == True:
                distance = math.sqrt((player_pos[0] - building.x)**2 + (player_pos[1] - building.y)**2 + (player_pos[2] - building.size/2)**2)
                if distance <= building.size+25 and player_pos[0]+movement_x*2 <= building.x+(building.size)-28 and player_pos[1]+movement_y*2 <= building.y+(building.size)-28:
                    break_proximity = True
                    break_building = building
                    break
                else:
                    break_proximity = False
                    break_building = None

        #POWER UP
        #Sheild
        if shield_toggle == True:
            shield_left -= .0025
            shield_level = "".join(str('|') for i in range(2*int(shield_left)))
            if shield_left < 0:
                shield_toggle = False

        #Air support
        if support_power == True and target == None:
            target = Target()

        fire_truck.update()



    glutPostRedisplay()

def set_env():

    #BUILDINGS
    new_build = Building(-350,-300,4)
    buildings.append(new_build)
    new_build = Building(-800,-400,1,400,False)
    buildings.append(new_build)
    new_build = Building(-450,-750,1,400,False)
    buildings.append(new_build)

    #BREAKABLE

    new_build = Building(-325,-475,1,150,True)
    buildings.append(new_build)
    new_build = Building(-525,-275,1,150,True)
    buildings.append(new_build)

    #Fire HYDRANT
    new_hy = hydrant(200,200)
    hydrants.append(new_hy)
    new_hy = hydrant(400,-200)
    hydrants.append(new_hy)

    new_build = Building(-350,300,4)
    buildings.append(new_build)

    #tree
    new_tree = SakuraTree(1000,-1300)
    trees.append(new_tree)
    new_tree = SakuraTree(1300,-1000)
    trees.append(new_tree)

    #move = Movement_test(800,800,500,00,800,600)
    #moves.append(move)

def showScreen():
    global buildings
    """
    Display function to render the game scene:
    - Clears the screen and sets up the camera.
    - Draws everything of the screen
    """
    # Clear color and depth buffers
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()  # Reset modelview matrix
    glViewport(0, 0, 1000, 800)  # Set viewport size

    setupCamera()  # Configure camera perspective

    # Draw the grid (game floor)
    glBegin(GL_QUADS)
    color = [0,.55,0]
    if details == True:
        for i in range(int(right_boundary/GRID_LENGTH),int(left_boundary/GRID_LENGTH)):
            color = [0,.55,0]
            for j in range(int(-near_boundary/GRID_LENGTH),int(-far_boundary/GRID_LENGTH)):
                if i == -1 or i == 0 or j == 0 or j == 1:
                    color = [.45,.45,.45]
                glColor3f(color[0]-shadow_modifier*.5, color[1]-shadow_modifier*.5, color[2]-shadow_modifier*.5)
                glVertex3f(-GRID_LENGTH*i, GRID_LENGTH*j, 0)
                glVertex3f(-GRID_LENGTH*(i-1), GRID_LENGTH*j, 0)
                glVertex3f(-GRID_LENGTH*(i-1), GRID_LENGTH*(j-1), 0)
                glVertex3f(-GRID_LENGTH*i,GRID_LENGTH*(j-1), 0)

                color = [0,.55,0]
    else:
        glColor3f(color[0]-shadow_modifier*.5, color[1]-shadow_modifier*.5, color[2]-shadow_modifier*.5)
        glVertex3f(left_boundary, far_boundary, 0)
        glVertex3f(right_boundary, far_boundary, 0)
        glVertex3f(right_boundary, near_boundary, 0)
        glVertex3f(left_boundary,near_boundary, 0)

        middle = left_boundary+right_boundary
        center = near_boundary+far_boundary
        color = [.45,.45,.45]
        glColor3f(color[0]-shadow_modifier*.5, color[1]-shadow_modifier*.5, color[2]-shadow_modifier*.5)
        glVertex3f(middle, far_boundary, 2)
        glVertex3f(middle- 2*GRID_LENGTH, far_boundary, 2)
        glVertex3f(middle- 2*GRID_LENGTH, near_boundary, 2)
        glVertex3f(middle,near_boundary, 2)

        glVertex3f(left_boundary, center, 2)
        glVertex3f(right_boundary,center, 2)
        glVertex3f(right_boundary,center + 2*GRID_LENGTH, 2)
        glVertex3f(left_boundary,center+ 2*GRID_LENGTH, 2)

    glColor3f(sky_color[0],sky_color[1],sky_color[2])
    glVertex3f( right_boundary,far_boundary,0 )
    glVertex3f( right_boundary,far_boundary, max_height)
    glVertex3f(right_boundary,near_boundary, max_height)
    glVertex3f(right_boundary,near_boundary,0)


    glVertex3f( right_boundary,far_boundary,0 )
    glVertex3f( right_boundary,far_boundary, max_height)
    glVertex3f(left_boundary,far_boundary, max_height)
    glVertex3f(left_boundary,far_boundary,0)


    glVertex3f( left_boundary,far_boundary,0 )
    glVertex3f( left_boundary,far_boundary, max_height)
    glVertex3f(left_boundary,near_boundary, max_height)
    glVertex3f(left_boundary,near_boundary,0)


    glVertex3f( left_boundary,near_boundary,0 )
    glVertex3f( left_boundary,near_boundary, max_height)
    glVertex3f(right_boundary,near_boundary, max_height)
    glVertex3f(right_boundary,near_boundary,0)


    glVertex3f( left_boundary,far_boundary,max_height )
    glVertex3f( right_boundary,far_boundary, max_height)
    glVertex3f(right_boundary,near_boundary, max_height)
    glVertex3f(left_boundary,near_boundary,max_height)

    #POND
    glColor3f(.1,.1,.85)
    glVertex3f( left_boundary,far_boundary,1 )
    glVertex3f( 1030,far_boundary, 1)
    glVertex3f(1030,-1030,  1)
    glVertex3f(left_boundary,-1030, 1)

 #$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$#
    if toggle_shop == True:
        glColor3f(.2, .15, .15)
        glVertex3f( -750,-2*depth-510,-250 )
        glVertex3f( -750,-2*depth-510, 1250)
        glVertex3f(750,-2*depth-510, 1250)
        glVertex3f(750,-2*depth-510,-250)


    glEnd()

    #SHOP
    if toggle_shop == True:
        glPushMatrix()
        glColor3f(.4, .4, .4)
        glTranslatef(-750, -2*depth-500, 500)

        glRotatef(0,0,0,1)
        glScalef(1,1,50)
        glutSolidCube(30)
        glPopMatrix()
        glPushMatrix()  # Save the current matrix statew
        glColor3f(.4, .4, .4)
        glTranslatef(750, -2*depth-500, 500)

        glRotatef(0,0,0,1)
        glScalef(1,1,50)
        glutSolidCube(30)
        glPopMatrix()
        glPushMatrix()
        glColor3f(.4, .4, .4)
        glTranslatef(0, -2*depth-500, 1250)

        glRotatef(90,0,1,0)
        glScalef(1,1,50)
        glutSolidCube(30)
        glPopMatrix()

        glPushMatrix()
        glColor3f(.4, .4, .4)
        glTranslatef(0,-2*depth-500, -250)

        glRotatef(90,0,1,0)
        glScalef(1,1,50)
        glutSolidCube(30)
        glPopMatrix()

    # Display game info text at a fixed screen position
    if game_over == False and toggle_shop == False:
        draw_text(20, 670, f"Health:[{" "*int(2*(health_capacity*.85))}] {min(round(100*health_left/health_capacity,1),100.0)}%")
        draw_text(65, 670, f"{health_level}",[1,0,1])
        draw_text(20, 655, f"Water level:[{" "*int(2*(water_capacity*.85))}] {min(round(100*water_tank/water_capacity,1),100.0)}%")
        draw_text(95, 655, f"{water_level}",[0,0,.8])
        if shield_toggle == True:
            draw_text(452, 655, f"Shield Active",[0,0,0])
            draw_text(450,640, f"[{" "*int(2*(10*.85))}] {min(round(100*shield_left/10,1),100.0)}%")
            draw_text(457, 640, f"{shield_level}",[.95,.95,0])
        draw_text(850, 655, f"Money: {money}")
        draw_text(20, 640, f"Power up:")
        if len(inventory) >= 1:
            power_idx = shop_item[0].index(inventory[inventory_idx])
            draw_text(80, 640, f" {inventory[inventory_idx]}",power_color[power_idx])
        else:
            draw_text(80, 640, f"No Power equipped")
        draw_text(850, 640, f"Score: {score}")
        if refill == True:
            draw_text(20, 625, f"Press 'F' to refill water tank" )
        else:
            draw_text(20, 625, f"Nearest hydrant {round(closest_hydrant,2)}" )
        if break_proximity == True:
            draw_text(20, 610, f"Press 'Z' break building. Health remaining = {break_building.durability}" )
    elif toggle_shop == True:
        draw_text(450, 650, f"ITEM SHOP:")
        draw_text(675, 650, f"Money:{money}")
        draw_shop_slots()
    else:
        draw_text(20, 655, f"Game Over: Your Score: {score}")
        draw_text(20, 640, f"Press 'R' to restart.")

    #Connection frame
    if details == True:
        glPushMatrix()
        glColor3f(0,0,0)
        glTranslatef(-320,0,550)
        glScalef(10,600,10)
        glutSolidCube(1)
        glPopMatrix()
        glPushMatrix()
        glColor3f(0,0,0)
        glTranslatef(-380,0,550)
        glScalef(10,600,10)
        glutSolidCube(1)
        glPopMatrix()
        glPushMatrix()
        glColor3f(0,0,0)
        glTranslatef(-320,0,490)
        glScalef(10,600,10)
        glutSolidCube(1)
        glPopMatrix()
        glPushMatrix()
        glColor3f(0,0,0)
        glTranslatef(-380,0,490)
        glScalef(10,600,10)
        glutSolidCube(1)
        glPopMatrix()

        #Connection
        glPushMatrix()
        glColor3f(.45,.55,.65)
        glTranslatef(-350,0,520)
        glScalef(50,600,50)
        glutSolidCube(1)
        glPopMatrix()


    draw_shapes()
    # Swap buffers for smooth rendering (double buffering)
    glutSwapBuffers()

# Main function to set up OpenGL window and loop
def main():
    glutInit()
    set_env()
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB | GLUT_DEPTH)  # Double buffering, RGB color, depth test
    glutInitWindowSize(1000, 800)  # Window size
    glutInitWindowPosition(0, 0)  # Window position
    wind = glutCreateWindow(b"Fire Frenzy")  # Create the window

    glEnable(GL_DEPTH_TEST)
    glutDisplayFunc(showScreen)  # Register display function
    glutKeyboardFunc(keyboardListener)  # Register keyboard listener
    glutSpecialFunc(specialKeyListener)
    glutMouseFunc(mouseListener)
    glutIdleFunc(idle)  # Register the idle function to move the bullet automatically

    glutMainLoop()  # Enter the GLUT main loop

if __name__ == "__main__":
    main()