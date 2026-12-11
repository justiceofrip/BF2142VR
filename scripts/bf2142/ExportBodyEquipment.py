"""Build local holster visuals from an owned stock Weapons_client.zip.
The output contains game assets and must stay outside the source repository.
No input archive or game file is modified. Requires ffmpeg for DDS decoding.
"""
import argparse, struct, subprocess, tempfile, zipfile, json
from pathlib import Path
from RepairWeaponMeshes import Mesh

def export(source, output, ffmpeg, extra, decode=None, overlays=None, texture_size=256):
    if texture_size not in (128, 256): raise ValueError('Unsupported texture size')
    sources=[zipfile.ZipFile(source)]
    for path in (overlays or []):
        if Path(path).is_file(): sources.append(zipfile.ZipFile(path))
    lookup={}
    texture_lookup={}
    for path in extra:
        if not Path(path).is_file(): continue
        archive=zipfile.ZipFile(path)
        texture_lookup.update({n.lower().replace('\\','/'):(archive,n) for n in archive.namelist()})
    for archive in sources:
        for n in archive.namelist():
            key=n.lower().replace('\\','/')
            lookup[key]=(archive,n)
            texture_lookup[key]=(archive,n)
    textures={};models=[];report={}
    def resolve_texture(raw_path, mesh_dir):
        key=raw_path.decode('latin1').lower().replace('\\','/').removeprefix('objects/weapons/')
        if key in texture_lookup: return key
        rel=f'{mesh_dir}/textures/{Path(key).name}'
        if rel in texture_lookup: return rel
        return None
    def texture(key):
        if key in textures:return textures[key]
        if key not in texture_lookup:raise ValueError('Missing texture: '+key)
        raw=texture_lookup[key][0].read(texture_lookup[key][1])
        if decode is not None:pixels=decode(raw,texture_size)
        else:
            with tempfile.TemporaryDirectory() as folder:
                dds=Path(folder)/'source.dds';dds.write_bytes(raw)
                result=subprocess.run([str(ffmpeg),'-hide_banner','-loglevel','error','-i',str(dds),'-vf',f'scale={texture_size}:{texture_size}','-frames:v','1','-f','rawvideo','-pix_fmt','bgra','pipe:1'],capture_output=True,check=True)
            pixels=result.stdout
        if len(pixels)!=texture_size*texture_size*4:raise ValueError('DDS decode size')
        textures[key]=pixels;return pixels
    exported_names=set()
    for key,(archive,n) in sorted(lookup.items()):
        if not key.startswith('handheld/') or not key.endswith('.bundledmesh'):continue
        stem=Path(key).stem.lower()
        if stem in exported_names or not all(('a'<=c<='z') or ('0'<=c<='9') or c=='_' for c in stem) or len(stem)>48:continue
        try:
            m=Mesh(archive.read(n))
        except ValueError as err:
            report[stem]={'skipped_mesh':str(err)};continue
        if len(m.lods)<2:
            report[stem]={'skipped_mesh':'no_world_lod'};continue
        mats=[mat for mat in m.lods[1][0] if mat['alpha']==0 and mat['indices']]
        if not mats or len(mats)>16:
            report[stem]={'skipped_mesh':'invalid_material_count'};continue
        mesh_dir=Path(key).parent.parent.as_posix()
        resolved=[];missing=[]
        for mat in mats:
            tex_key=resolve_texture(mat['maps'][0],mesh_dir) if mat['maps'] else None
            if tex_key is None: missing.append(mat['maps'][0].decode('latin1') if mat['maps'] else '')
            else: resolved.append((mat,tex_key))
        if missing:
            report[stem]={'skipped_missing_texture':missing};continue
        if any(len(mat['vertices'])>65535 or len(mat['indices'])>60000 for mat,_ in resolved):
            report[stem]={'skipped_mesh':'oversized_draw'};continue
        name=stem.encode('ascii')
        data=bytearray();faces=0
        for mat,tex_key in resolved:
            tex=texture(tex_key);v=mat['vertices'];ix=mat['indices'];faces+=len(ix)//3
            data+=struct.pack('<4I',len(v),len(ix),texture_size,texture_size)
            for vertex in v:data+=struct.pack('<5f',*struct.unpack_from('<3f',vertex),*struct.unpack_from('<2f',vertex,28))
            data+=struct.pack('<'+str(len(ix))+'H',*ix)+tex
        models.append(struct.pack('<I',len(name))+name+struct.pack('<I',len(resolved))+data)
        exported_names.add(stem)
        report[stem]=faces
    output.parent.mkdir(parents=True,exist_ok=True)
    if output.exists():raise ValueError('Refusing to replace an existing asset pack')
    output.write_bytes(b'BFHP0001'+struct.pack('<I',len(models))+b''.join(models))
    output.with_suffix('.json').write_text(json.dumps(report,indent=2))
    print('Exported',len(models),'models;',output.stat().st_size,'bytes:',output)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--input',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--ffmpeg',type=Path,required=True);p.add_argument('--textures',type=Path,action='append',default=[]);p.add_argument('--overlay',type=Path,action='append',default=[]);p.add_argument('--texture-size',type=int,choices=[128,256],default=256);a=p.parse_args();export(a.input,a.output,a.ffmpeg,a.textures,overlays=a.overlay,texture_size=a.texture_size)
