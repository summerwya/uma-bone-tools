# By summerwya, https://github.com/summerwya/umamusume-game-ripped-model-fixer

import bpy
import re

armature = bpy.context.active_object
previous_mode = armature.mode

# Check if current selected object is an armature
if not armature or armature.type != 'ARMATURE':
    
    raise TypeError("Active object is not an armature.")

# Switch to edit mode
bpy.ops.object.mode_set(mode='EDIT')

# Hide useless bones in pose mode
def hide_useless_bones(armature):
    hide_these = list(map(re.compile, [
        r'_handle$',
        r'_Handle$',
        r'_attach$', # Because of head_attach
        r'_Attach_', # There's bones in the hand named "Hand_Attach_RL"
        r'^Head_shade_start$',
        r'^Head_height$',
        
        r'Sp_Hi_MSkirt0_[FRL]?[FBRL]?[FBRL]?_02', # Skirt bones, a little buggy
    
        # Bones that deform but unnecessary
        r'^Eyelashes_[LR]$',
        r'^Eye.*',
        r'^Cheek_[RL]$',
        r'^Cheek_offset.*',
        r'^Mouth_',
        r'^Tooth_',
    ]))
    
    bpy.ops.object.mode_set(mode='POSE')
    for bone in armature.data.bones:
        if any(pattern.search(bone.name) for pattern in hide_these):
            bone.hide = True
            print(f'Hidden {bone.name}')

# Start the cleaning process
print('Started')
hide_useless_bones(armature)

# Restore previous mode
bpy.ops.object.mode_set(mode=previous_mode)
