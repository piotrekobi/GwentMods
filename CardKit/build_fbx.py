"""blender --background --python build_fbx.py -- <card dir>: editable .blend + card.fbx (clips CardIntro / CardLoop)"""
import bpy,numpy as np,os,sys,json
from mathutils import Matrix,Vector
D=os.path.abspath(sys.argv[sys.argv.index('--')+1]); Z=np.load(D+'/out/rig.npz'); J=json.load(open(D+'/out/card.json')); names=[str(n) for n in Z['names']]; C=np.array([[1,0,0],[0,0,1],[0,1,0]],float)
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; sc.render.fps=30; sc.unit_settings.system='NONE'
arm=bpy.data.armatures.new('Card_Rig'); ao=bpy.data.objects.new('Card_Rig',arm); sc.collection.objects.link(ao); bpy.context.view_layer.objects.active=ao; ao.select_set(True); bpy.ops.object.mode_set(mode='EDIT')
for i,n in enumerate(names):
    b=arm.edit_bones.new(n); h=Vector(C@Z['rest'][i]); b.head=h; b.tail=h+Vector((0,.35,0)); b.roll=0
    if i: b.parent=arm.edit_bones['root']
bpy.ops.object.mode_set(mode='OBJECT'); MATS={}
for g in J['atlases']:
    img=bpy.data.images.load(D+f'/out/{g}.png'); img.alpha_mode='CHANNEL_PACKED'; mat=bpy.data.materials.new('Card_'+g); mat.use_nodes=True; nt=mat.node_tree; nt.nodes.clear(); t=nt.nodes.new('ShaderNodeTexImage'); t.image=img; e=nt.nodes.new('ShaderNodeEmission'); tr=nt.nodes.new('ShaderNodeBsdfTransparent'); mx=nt.nodes.new('ShaderNodeMixShader'); o=nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(t.outputs[0],e.inputs[0]); nt.links.new(t.outputs[1],mx.inputs[0]); nt.links.new(tr.outputs[0],mx.inputs[1]); nt.links.new(e.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],o.inputs[0]); MATS[g]=mat
for k,q in enumerate(J['layers']):
    l=q['name']; v=Z[l+'_v']@C.T; f=Z[l+'_tri']; me=bpy.data.meshes.new('Mesh_%02d_%s'%(k,l)); a,b,c=v[f[:,0]],v[f[:,1]],v[f[:,2]]; ny=np.cross(b-a,c-a)[:,1]; f=np.where((ny>0)[:,None],f[:,[0,2,1]],f)
    me.from_pydata(v.tolist(),[],f.tolist()); uv=me.uv_layers.new(name='UVMap'); li=np.empty(len(me.loops),int); me.loops.foreach_get('vertex_index',li); u=Z[l+'_uv'][li]; uv.data.foreach_set('uv',np.stack([u[:,0],1-u[:,1]],1).ravel()); me.materials.append(MATS[q['atlas']])
    ob=bpy.data.objects.new(me.name,me); sc.collection.objects.link(ob); ob.parent=ao; bi,bw=Z[l+'_bi'],Z[l+'_bw']
    for b_ in np.unique(bi[bw>1e-4]):
        g=ob.vertex_groups.new(name=names[b_]); r,cc=np.where((bi==b_)&(bw>1e-4))
        for i,j in zip(r,cc): g.add([int(i)],float(bw[i,j]),'ADD')
    m=ob.modifiers.new('Armature','ARMATURE'); m.object=ao
B0=np.array(arm.bones[names[0]].matrix_local.to_3x3()); K=B0.T@C; ao.animation_data_create()
for clip,key in(('CardIntro','intro'),('CardLoop','loop'))[0 if J['intro'] else 1:]:
    T,R,S=Z[key+'_t'],Z[key+'_r'],Z[key+'_s']; act=bpy.data.actions.new(clip); act.use_fake_user=True; ao.animation_data.action=act
    slot=act.slots.new(id_type='OBJECT',name='Card_Rig'); ao.animation_data.action_slot=slot; bag=act.layers.new('L').strips.new(type='KEYFRAME').channelbag(slot,ensure=True); n=len(T); fr=np.arange(n,dtype=float)
    for i,nme in enumerate(names):
        pb=ao.pose.bones[nme]; pb.rotation_mode='QUATERNION'; loc=(T[:,i]-Z['rest'][i])@K.T; still=np.abs(R[:,i]-np.eye(3)).max()<1e-7; ch=[('location',loc)]
        if not still:
            q=np.array([Matrix(K@m@K.T).to_quaternion() for m in R[:,i]])
            for f in range(1,n):
                if q[f]@q[f-1]<0: q[f]*=-1
            ch.append(('rotation_quaternion',q))
        if np.abs(S[:,i]-1).max()>1e-7: ch.append(('scale',(np.abs(K)@S[:,i].T).T))
        for path,arr in ch:
            for c in range(arr.shape[1]):
                fc=bag.fcurves.new(f'pose.bones["{nme}"].{path}',index=c,group_name=nme); fc.keyframe_points.add(n); fc.keyframe_points.foreach_set('co',np.stack([fr,arr[:,c]],1).ravel()); fc.keyframe_points.foreach_set('interpolation',[1]*n); fc.update()
    tk=ao.animation_data.nla_tracks.new(); tk.name=clip; st=tk.strips.new(clip,0,act)
    try: st.action_slot=slot
    except Exception as ex: print(ex)
    tk.mute=False; st.extrapolation='NOTHING'
ao.animation_data.action=None; sc.frame_start=0; sc.frame_end=J['loop']
for pb in ao.pose.bones: pb.location=(0,0,0); pb.rotation_quaternion=(1,0,0,0); pb.scale=(1,1,1)
sc.frame_set(-10); bpy.context.view_layer.update(); print('rest error',max((ao.pose.bones[n].head-arm.bones[n].head_local).length for n in names))
bpy.ops.wm.save_as_mainfile(filepath=D+'/out/card.blend')
bpy.ops.export_scene.fbx(filepath=D+'/out/card.fbx',object_types={'ARMATURE','MESH'},add_leaf_bones=False,use_armature_deform_only=False,bake_anim=True,bake_anim_use_all_bones=True,bake_anim_use_nla_strips=True,bake_anim_use_all_actions=False,bake_anim_force_startend_keying=True,bake_anim_simplify_factor=0,bake_anim_step=1,mesh_smooth_type='FACE',use_mesh_modifiers=False,apply_unit_scale=True,apply_scale_options='FBX_SCALE_ALL',axis_forward='-Z',axis_up='Y')
print('DONE')
