from panda3d.core import loadPrcFileData
loadPrcFileData('', 'gl-version 3 3')
loadPrcFileData('', 'gl-check-errors #f')

from ursina import *
from ursina.prefabs.first_person_controller import FirstPersonController
from ursina import Ursina, build

app = Ursina()

#screen text 
message_text = Text("", position=(0, -0.4), scale=1.5, color=color.yellow, origin=(0,0))

#show which one is selected
block_indicator = Text("Block: Dirt", position=(0.8, 0.45), scale=1.5, color=color.white, origin=(0,0))

player = FirstPersonController(position=(9.5, 2, 9.5), jump_height=1)
player.speed = 10
player.gravity = 1  

normal_speed = 10
normal_gravity = 1

# textures
dirt_texture = load_texture('dirt.png')      
log_texture = load_texture('log.png')       
stone_texture = load_texture('cobblestone.png')      
hellstone_texture = load_texture('hellstone.png')      
lucky_block_texture = load_texture('luckyblock.png')
slime_texture = load_texture('slime.png')
grass_texture = load_texture('grass.png')

# list of textures
block_options = [dirt_texture, log_texture, stone_texture, hellstone_texture, lucky_block_texture, slime_texture, grass_texture]
block_names = ["Dirt", "Log", "Cobblestone", "Hellstone", "Lucky Block", "Slime", "Grass"]
selected_block_index = 0 
selected_texture = block_options[selected_block_index]  

#built in function for the sky 
Sky()

#make the grid and the base of the map
boxes = []


world_size = 20
world_height = 3
for y in range(world_height):
    for x in range(world_size):
        for z in range(world_size):
            texture = ['hellstone.png', 'dirt.png', 'grass1.png'][y]
            box = Button(color=color.white, model='cube', position=(x+0.5, y, z+0.5), texture=texture, parent=scene, origin_y=0.5)
            boxes.append(box)
        

#let the message fade away after a time 
def show_message(msg, duration=2):
    
    message_text.text = msg
    invoke(setattr, message_text, 'text', '', delay=duration)

def update():
    # Check if player is standing on slime
    feet_pos = player.position + Vec3(0, -0.6, 0)  # At player's feet
    hit_info = raycast(feet_pos, Vec3(0, -1, 0), distance=0.5, ignore=(player,))
    
    is_on_slime = False
    if hit_info.hit and hasattr(hit_info.entity, 'is_slime'):
        is_on_slime = True
    
    if is_on_slime:
        # On slime - slow movement
        player.speed = 1.5
        player.gravity = 1.2  # Slightly higher gravity on slime
        player.jump_height = 5  # Lower jump on slime
        if not hasattr(player, 'was_on_slime'):
            player.was_on_slime = True
            print("ON SLIME - Speed: 3")
    else:
        # On normal ground
        player.speed = normal_speed
        player.gravity = normal_gravity
        player.jump_height = 1
        if hasattr(player, 'was_on_slime'):
            del player.was_on_slime
            print("ON LAND - Speed:", normal_speed)

#takes the user input 
def input(key):
    global selected_block_index, selected_texture, block_options
    
    # Block selection with number keys
    if key == '1':
        selected_block_index = 0
        selected_texture = block_options[0]
        block_indicator.text = "Block: Dirt"
        show_message("Selected: Dirt")
    if key == '2':
        selected_block_index = 1
        selected_texture = block_options[1]
        block_indicator.text = "Block: Log"
        show_message("Selected: Log")
    if key == '3':
        selected_block_index = 2
        selected_texture = block_options[2]
        block_indicator.text = "Block: Cobblestone"
        show_message("Selected: Cobblestone")
    if key == '4':
        selected_block_index = 3
        selected_texture = block_options[3]
        block_indicator.text = "Block: Hellstone"
        show_message("Selected: Hellstone")
    if key == '5':
        selected_block_index = 4
        selected_texture = block_options[4]
        block_indicator.text = "Block: Lucky Block"
        show_message("Selected: Lucky Block")
    if key == '6':
        selected_block_index = 5
        selected_texture = block_options[5]
        block_indicator.text = "Block: Slime"
        show_message("Selected: Slime")
    if key == '7':
        selected_block_index = 6
        selected_texture = block_options[6]
        block_indicator.text = "Block: Grass"
        show_message("Selected: Grass")

    # Exit
    if key == 'escape':
        application.quit()

    #respawn
    if key == 'r':
        ground_y = None
        for y in range(int(player.position.y), -50, -1):
            check_pos = Vec3(player.position.x, y, player.position.z)

            for box in boxes:
                if box.position == check_pos:
                    ground_y = y + 1.5 
                    break
                if ground_y is not None:
                    break
    
        if ground_y is not None:
            player.position = (player.position.x, ground_y, player.position.z)
            player.speed = normal_speed
            player.gravity = normal_gravity
            player.jump_height = 1
            print(f"RESPAWNED to ground at Y={ground_y}")
            show_message("Respawned to safe ground!", duration=2)
        else:
            player.position = (9.5, 2, 9.5)
            print("RESPAWNED to default spawn (no ground below)")
            show_message("Respawned to start!", duration=2)

    # PLACE BLOCK (left mouse click)
    if key == 'left mouse down':
        for box in boxes:
            if box.hovered:
                place_pos = box.position + mouse.normal
                
                if selected_block_index == 5: 
                    new = Button(  
                    color = color.white,
                    model='cube', 
                    position=place_pos, 
                    texture=slime_texture,
                    parent=scene, 
                    origin_y=0.5,
                    collider='box'
                    )
                    new.is_slime = True
                    boxes.append(new)
                    show_message("Placed Slime", duration=1.5)
                else:
                   
                    new = Button(
                        color = color.white,
                        model='cube', 
                        position=place_pos, 
                        texture=selected_texture, 
                        parent=scene, 
                        origin_y=0.5,
                        collider='box'
                    )
                    boxes.append(new)
                    show_message(f"Placed {block_names[selected_block_index]}", duration=1.5)
                break
    

    if key == 'right mouse down':

        broken = False
        for box in boxes:
            if box.hovered:
                boxes.remove(box)
                destroy(box)
                show_message("Block removed", duration=1.5)
                broken = True
                break

app.run()
