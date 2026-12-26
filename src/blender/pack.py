# 让打包贴图在不同机器上解包时也使用相对路径。
for im in bpy.data.images:
 if im.source!='FILE' or not im.packed_file:continue
 filename=Path(im.filepath.replace(chr(92),'/')).name
 im.filepath_raw='//tmp/assets/'+filename
 for saved in im.packed_files:saved.filepath=im.filepath_raw
S.render.filepath='//渲染/'
bpy.ops.wm.save_as_mainfile(filepath=str(base/'沈阳市第二十中学·北五马路41号.blend'),compress=True,relative_remap=False)
