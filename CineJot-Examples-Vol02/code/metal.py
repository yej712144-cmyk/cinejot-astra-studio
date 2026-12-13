import bpy
p=bpy.context.preferences.addons['cycles'].preferences
p.compute_device_type='METAL'
p.get_devices_for_type('METAL')
for d in p.devices:d.use=d.type=='METAL'
s=bpy.context.scene;s.cycles.device='GPU'
s.cycles.samples=4
if hasattr(s.cycles,'denoising_use_gpu'):s.cycles.denoising_use_gpu=True
s.cycles.denoising_input_passes='RGB_ALBEDO'
