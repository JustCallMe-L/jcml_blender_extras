# Cycles Optimizer for Blender (By: Just Call Me 'L')
# blender documentation and random stack overflow users came in clutch with writing the script :fold: plz enjoy ty tyyy

# //////////////////////////////////////////////////////////////////
#                       [ Class Imports ]
# { import the bpy class, contains definitions for all of blender’s data types }
import bpy
import sys
import gpu

# { import the Persistent class from bpy.app.handlers, to run across multiple files }
from bpy.app.handlers import persistent

# < TESTED BLENDER VERSIONS >
# 4.5.2 : YES
# 5.2.0 : YES
# 5.3.0 : N/A
# 5.4.0 : N/A



# //////////////////////////////////////////////////////////////////



# //////////////////////////////////////////////////////////////////
#               [ Default Variable Configurations ]

# How many samples should be used in rendering (Multiples of 4)
render_samples = 16

# How many subdivisions should be used for simplification (Default = 6)
maximum_subdivisions = 6

# The size of the tiles that are used when rendering (Multiples of 2)
render_tile_size = 1024

# The maximum time a frame should render for 
max_time_limit = 30

# The Render Device Type. Choose 'CUDA' or 'OPTIX'
render_device_type = 'CUDA'

# The max steps for volumes.
max_render_volume_steps = 512

# DO NOT CHANGE THESE VARIABLES! THESE IS FOR VERSION CONTROL!
blender_version = bpy.app.version
vulkan_version = (4, 5, 0)

# { set with render settings function, read by pop-up }
needs_restart = False

# //////////////////////////////////////////////////////////////////



# //////////////////////////////////////////////////////////////////
#               [ All that other stuff lol ]

# { create the side panel item }
class OptimizeTab(bpy.types.Panel):
    bl_label = "JCML'S Cycles Render Optimizer"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "Cycles Optimize"

    def draw(self, context):
        layout = self.layout
        layout.operator("wm.change_render_settings", icon='RENDER_STILL')

        layout.label(text="Makes Cycles renders run faster!")

# { create the pressable button }
class ChangeRenderSettingButton(bpy.types.Operator):
    bl_idname = "wm.change_render_settings"
    bl_label = "Apply Render Settings" 
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):
        change_render_settings()
        self.report({'INFO'}, "Render Settings Applied!")
        bpy.ops.wm.cycles_optimize_popup('INVOKE_DEFAULT')
        return {'FINISHED'}

# { class for final pop-up menu }
class BackendPopupMenu(bpy.types.Operator):
    # { set the id name for the window }
    bl_idname = "wm.cycles_optimize_popup"

    # { set the label of the window }
    bl_label = "Settings Applied!"

    # { draw additional texts to the pop-up window }
    def draw(self, context):
        layout = self.layout

        if needs_restart:
            layout.label(text = "Please restart Blender for the new GPU backend to take effect. Thank you :)")
        else:
            layout.label(text = "You can now close the script. Thank you :)")

    def execute(self, context):
        return {'FINISHED'}

    def invoke(self, context, event):
        # { center the box in the middle of the screen... with the mouse- thanks blender }
        #win = context.window
        #win.cursor_warp(win.width // 2, win.height // 2)
        return context.window_manager.invoke_props_dialog(self)


# store all classes
classes = (
    OptimizeTab,
    ChangeRenderSettingButton,
    BackendPopupMenu
)        

# register and unregister all classes
def register():
    for cls in classes:
        bpy.utils.register_class(cls)


def unregister():
    for cls in classes:
        bpy.utils.unregister_class(cls)


if __name__ == "__main__":
    register()


# { ACTUALLY CHANGE THE RENDER SETTINGS }
def change_render_settings():
    global needs_restart
    needs_restart = False

    # { check for vulkan on versions AFTER blender 4.5.0... i think idk if this updated or not }
    if blender_version > vulkan_version:
        # { BUG FIX !! Mac uses different thing so like, adjust for that lmao }
        target_backend = 'METAL' if sys.platform == 'darwin' else 'VULKAN'

        # { check if vulkan is enabled in User Preferences, set if it is not set }
        if bpy.context.preferences.system.gpu_backend != target_backend:
            bpy.context.preferences.system.gpu_backend = target_backend

        # { backend that is actually running... if it does not match, request restart }
        needs_restart = (gpu.platform.backend_type_get() != target_backend)

    # { set the computer render device type for cycles }
    cycles_prefs = bpy.context.preferences.addons['cycles'].preferences
    cycles_prefs.compute_device_type = render_device_type

    # Enable all CUDA devices and disable others
    for device in cycles_prefs.devices:
        if device.type == render_device_type:
            device.use = True
        else:
            device.use = False

    # Set autopack 
    bpy.data.use_autopack = True

    # { save user preferences }
    bpy.ops.wm.save_userpref()

    # { get every scene and set the settings for each one }
    for scene in bpy.data.scenes:
        # { set the initial cycles settings }
        scene.render.engine = 'CYCLES'  # set the render engine
        scene.cycles.device = 'GPU' # set the cycles rendering device
        
        # { enable the "Open Shading Language" option if the render engine is set to "OptiX" }
        if render_device_type == 'OPTIX':
            scene.cycles.shading_system = True # Enable the cycles shading system
        
        # { adjust sample settings, denoise will be used to accommodate for this }
        scene.cycles.samples = render_samples # render samples
        scene.cycles.preview_samples = render_samples # viewport samples
        
        scene.cycles.use_adaptive_sampling = True # enable adaptive sampling
        scene.cycles.preview_adaptive_threshold = 0.01 # preview adaptive threshold
        scene.cycles.adaptive_threshold = 0.01 # noise threshold
        
        # { control denoising }
        scene.cycles.use_preview_denoising = True # enable denoising (preview)
        scene.cycles.use_denoising = True # enable denoising (render)
        scene.cycles.denoiser = 'OPENIMAGEDENOISE'  # set the denoiser engine to OpenImageDenoise
        scene.cycles.denoising_use_gpu = True # set the gpu as the target for denoising
        # found out the above option the hard way...
        
        # Set denoising device to GPU for each view layer ... ONLY do this if its under Blender 5.0.X
        if blender_version < (5, 0, 0):
            for view_layer in scene.view_layers:
                view_layer.cycles.denoising_device = 'GPU'
        
        # The maximum time a frame should render for 
        scene.cycles.time_limit = max_time_limit
        
        # { enable camera culling }
        scene.render.use_simplify = True
        scene.cycles.use_camera_cull = True
        
        # lower cull number = less visible out of frame (can affect in-frame)
        # higher cull number = more visible out of frame
        scene.cycles.camera_cull_margin = 0.12 
        
        scene.render.simplify_subdivision = maximum_subdivisions  # max viewport subdivisions
        scene.render.simplify_subdivision_render = maximum_subdivisions  # max render subdivisions
        
        # { other optimizations }
        # Set persistant layer support 
        if blender_version < (5, 0, 0): # ...ONLY do this if its under Blender 5.0.X
            scene.cycles.use_persistent_data = True # faster renders
        scene.render.use_persistent_data = True # faster renders
        scene.cycles.tile_size = render_tile_size
        scene.cycles.volume_max_steps =  max_render_volume_steps
        
        # { some HIDDEN stuff for the compositor I didn't even know about ;/ }
        scene.render.compositor_device = 'GPU'
        scene.render.compositor_denoise_device = 'GPU'

# //////////////////////////////////////////////////////////////////





