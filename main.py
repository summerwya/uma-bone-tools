bl_info = {
    "name": "Uma Bone Tools",
    "author": "summerwya",
    "version": (1, 0),
    "blender": (4, 2, 0),
    "category": "Rigging",
}

import bpy
import re

PHYSICS_BONES = list(map(re.compile, [
    r'^Sp_.+(Hair|Ribbon|Acc|Skirt|Sleeve|Tail).+00$',
    r'^Ear'
]))

USELESS_BONES = list(map(re.compile, [
    r'_handle$',
    r'_Handle$',
    r'_attach$', # Because of head_attach
    r'_Attach_', # There's bones in the hand named "Hand_Attach_RL"
    r'_attach_',
    r'^Head_shade_start$',
    r'^Head_height$',
    
    r'Sp_Hi_MSkirt0_[FRL]?[FBRL]?[FBRL]?_02', # Skirt bones, a little buggy
    r'Sp_He_Ear0_[RL]_0[12]',

    # Bones that deform but unnecessary
    r'^Eyelashes_[LR]$',
    r'^Eye.*',
    r'^Cheek_[RL]$',
    r'^Cheek_offset.*',
    r'^Mouth_',
    r'^Tooth_',
]))

class SelectPhysicsBones(bpy.types.Operator):
    bl_idname = "object.select_physics_bones"
    bl_label = "Select Physics Bones"
    bl_description = "Selects hair, accessory, ribbon, sleeve, skirt, ear, and tail bones"
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):
        obj = context.active_object
        if not obj or obj.type != 'ARMATURE':
            self.report({'WARNING'}, "You don't have an armature selected")
            return {'CANCELLED'}
        
        bpy.ops.object.mode_set(mode='POSE')
        selected_count = 0
        
        def select_children(bone):
            nonlocal selected_count
            for child in bone.children:
                child.select = True
                selected_count += 1
                select_children(child)
        
        for bone in obj.data.bones:
            if any(pattern.search(bone.name) for pattern in PHYSICS_BONES):
                bone.select = True
                selected_count += 1
                select_children(bone)
        
        self.report({'INFO'}, f'Selected {selected_count} Physics Bone(s)')
        return {'FINISHED'}

class HideUselessBones(bpy.types.Operator):
    bl_idname = "object.hide_useless_bones"
    bl_label = "Hide Useless bones"
    bl_description = "Hides useless bones from the uma armature"
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):
        obj = context.active_object
        if not obj or obj.type != 'ARMATURE':
            self.report({'WARNING'}, "You don't have an armature selected")
            return {'CANCELLED'}
                
        bpy.ops.object.mode_set(mode='POSE')
        hidden_count = 0
        
        for bone in context.active_object.data.bones:
            if any(pattern.search(bone.name) for pattern in USELESS_BONES):
                bone.hide = True
                hidden_count += 1
                
        self.report({'INFO'}, f'Hidden {hidden_count} Useless Bone(s)')
        return {'FINISHED'}

class AddonSidePanel(bpy.types.Panel):
    bl_label = "Uma Bones"
    bl_idname = "uma_bone_panel"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "Uma Bone Tools"

    def draw(self, context):
        layout = self.layout
        
        obj = context.active_object
        if obj and obj.type == 'ARMATURE':
            layout.label(text="Bone Actions")
            layout.operator(HideUselessBones.bl_idname, icon='HIDE_ON')
            layout.operator(SelectPhysicsBones.bl_idname, icon='BONE_DATA')
        else:
            layout.label(text="Please select an Armature", icon='NOT_FOUND')

classes = [
    SelectPhysicsBones,
    HideUselessBones,
    AddonSidePanel
]

def register():
    for cls in classes:
        bpy.utils.register_class(cls)

def unregister():
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)

if __name__ == "__main__":
    register()
