bl_info = {
    "name": "Uma Bone Tools",
    "author": "summerwya",
    "version": (1, 0),
    "blender": (4, 2, 0),
    "category": "Rigging",
}

import bpy
import re

RIG_HIGH_MOVEMENT_BONES = list(map(re.compile, [
    r'hand_ik\.[RL]$',
    r'^hips',
    r'^chest',
    r'^eyes',
    r'foot_ik\.[RL]$'
]))
RIG_LOW_MOVEMENT_BONES = list(map(re.compile, [
    r'^head',
    r'^neck',
    r'(f_|thumb).+\.01\.[RL]$',
    r'shoulder\.[RL]$'
]))

MMD_PHYSICS_BONES = list(map(re.compile, [
    # TODO - Should BustX_02 and its children be selected for physics? (There's only ever two breast bones)
    r'^Sp_.+(Hair|Ribbon|Acc|Skirt|Sleeve|Tail|Jacket|Collar|Hat|Frill|Pareo|Leaf|Mantle).+00$',
    r'^Ear'
]))

MMD_USELESS_BONES = list(map(re.compile, [
    r'_handle$',
    r'_Handle$',
    r'_attach$', # Because of head_attach
    r'_Attach_', # There's bones in the hand named "Hand_Attach_RL"
    r'_attach_',
    r'^Head_shade_start',
    r'^Head_height',
    r'^Sp_He_Ear0_[RL]_0[12]',
    r'^M_Line00',

    # Bones that deform but unnecessary
    r'^Eyelashes_[LR]$',
    r'^Eye.*',
    r'^Cheek_[RL]$',
    r'^Cheek_offset.*',
    r'^Mouth_',
    r'^Tooth_',
]))

# SECTION - MMD Actions
class SelectMMDPhysicsBones(bpy.types.Operator):
    bl_idname = "object.select_mmd_physics_bones"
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
            if any(pattern.search(bone.name) for pattern in MMD_PHYSICS_BONES):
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
            if any(pattern.search(bone.name) for pattern in MMD_USELESS_BONES):
                bone.hide = True
                hidden_count += 1
                
        self.report({'INFO'}, f'Hidden {hidden_count} Useless Bone(s)')
        return {'FINISHED'}
    

class SelectSkirtBones(bpy.types.Operator):
    bl_idname = "object.select_skirt_bones"
    bl_label = "Selects Skirt Bones"
    bl_description = "Selects all Skirt Bones"
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):
        obj = context.active_object
        if not obj or obj.type != 'ARMATURE':
            self.report({'WARNING'}, "You don't have an armature selected")
            return {'CANCELLED'}
                
        bpy.ops.object.mode_set(mode='POSE')
        selected_count = 0
        
        for bone in context.active_object.data.bones:
            if re.compile(r'^Sp_.+Skirt').search(bone.name):
                bone.select = True
                selected_count += 1
            
        self.report({'INFO'}, f'Selected {selected_count} Skirt Bone(s)')
        return {'FINISHED'}
#!SECTION

# SECTION - Rig Actions
class SelectRIGHighMovementBones(bpy.types.Operator):
    bl_idname = "object.select_rig_high_movement_bones"
    bl_label = "Select High Movement Bones"
    bl_description = "Selects hands, feet, eyes, chest, and hips="
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):
        obj = context.active_object
        if not obj or obj.type != 'ARMATURE':
            self.report({'WARNING'}, "You don't have an armature selected")
            return {'CANCELLED'}
        
        bpy.ops.object.mode_set(mode='POSE')
        selected_count = 0
        
        for bone in obj.data.bones:
            if any(pattern.search(bone.name) for pattern in RIG_HIGH_MOVEMENT_BONES):
                bone.select = True
                selected_count += 1
        
        self.report({'INFO'}, f'Selected {selected_count} Physics Bone(s)')
        return {'FINISHED'}

class SelectRIGLowMovementBones(bpy.types.Operator):
    bl_idname = "object.select_rig_low_movement_bones"
    bl_label = "Select Low Movement Bones"
    bl_description = "Selects fingers, shoulders, neck, and the head"
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):
        obj = context.active_object
        if not obj or obj.type != 'ARMATURE':
            self.report({'WARNING'}, "You don't have an armature selected")
            return {'CANCELLED'}
        
        bpy.ops.object.mode_set(mode='POSE')
        selected_count = 0
        
        for bone in obj.data.bones:
            if any(pattern.search(bone.name) for pattern in RIG_LOW_MOVEMENT_BONES):
                bone.select = True
                selected_count += 1
        
        self.report({'INFO'}, f'Selected {selected_count} Physics Bone(s)')
        return {'FINISHED'}
#!SECTION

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
            layout.label(text="MMD Bone Actions")
            layout.operator(HideUselessBones.bl_idname, icon='HIDE_ON')
            layout.operator(SelectMMDPhysicsBones.bl_idname, icon='BONE_DATA')
            layout.operator(SelectSkirtBones.bl_idname, icon="BONE_DATA")
            
            layout.separator()
            
            layout.label(text="Rigify RIG Bone Actions")
            layout.operator(SelectRIGHighMovementBones.bl_idname, icon='BONE_DATA')
            layout.operator(SelectRIGLowMovementBones.bl_idname, icon='BONE_DATA')
        else:
            layout.label(text="Please select an Armature", icon='NOT_FOUND')

classes = [
    SelectMMDPhysicsBones,
    SelectSkirtBones,
    SelectRIGHighMovementBones,
    SelectRIGLowMovementBones,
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
