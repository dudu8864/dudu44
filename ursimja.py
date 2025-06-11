from ursina import *
from ursina.prefabs.first_person_controller import FirstPersonController

app = Ursina()
player = FirstPersonController()
player.jump_height = 3
player.gravity = 0.9
player.speed = 10

normal_speed = 10
run_speed = 20
player.speed = normal_speed

def update():
    if held_keys['shift']:  # 쉬프트 키를 누르고 있을 때
        player.speed = run_speed  # 속도 증가
    else:  # 쉬프트 키를 떼면
        player.speed = normal_speed

def input(key):
    if key == 'escape':
        app.quit()


land = Entity(
    model = 'plane',
    texture = 'brick',
    scale = 100,
    collider = 'mesh'
)

cube = Entity(
    model = 'cube',
    texture = 'white_cube',
    scale = 2,
    color = color.yellow,
    position = (0,5,2),
    collider = 'mesh'
)

cube2 = Entity(
    model = 'cube',
    texture = 'white_cube',
    scale = 2,
    color = color.red,
    position = (0,3,4),
    collider = 'mesh'
)

cube3 = Entity(
    model = 'cube',
    texture = 'white_cube',
    scale = 2,
    color = color.blue,
    position = (0,1,6),
    collider = 'mesh'
)

#def update():
    #cube.rotation_x = cube.rotation_x + 0.5
    #land.rotation_x += 5

app.run()