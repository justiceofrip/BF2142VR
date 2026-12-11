"""Read-only sight coverage audit against an owned BF2142 installation.
No executable/game asset is copied or modified. An unknown optical weapon,
missing HUD route or mismatched stock zoom factor fails the audit.
"""
import argparse
import json
import re
import zipfile
from pathlib import Path

IRON_SIGHTS = {'eu_handgun', 'as_handgun', 'handgun_eu_omnicorp_auto9', 'handgun_magnum', 'smg_pistol',
               'eu_duplex_shotgun', 'eu_duplex_shotgun_smk', 'eu_gauss_rifle', 'eu_gauss_rifle_alt',
               'eu_gauss_rifle_rocket', 'eu_jackhammer', 'eu_knight_mkii', 'sht_vega', 'type19',
               'unl_auto_gl', 'unl_magnetic_launcher'}
NUMBER = r'[-+]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][-+]?\d+)?f?'
PROFILE = re.compile(
    r'\{"(?P<name>\w+)",\{(?P<x>'+NUMBER+r'),(?P<y>'+NUMBER+r'),(?P<z>'+NUMBER+r')\},'
    r'(?P<w>'+NUMBER+r'),(?P<h>'+NUMBER+r'),(?P<rect>true|false),'
    r'(?P<factor>'+NUMBER+r'),(?P<mag>'+NUMBER+r')(?P<rest>(?:,(?:true|false|'+NUMBER+r'))*)\}')

def commands(text):
    comment = False
    for raw in text.splitlines():
        words = raw.strip().split()
        if not words:
            continue
        if words[0].lower() == 'beginrem':
            comment = True
        elif words[0].lower() == 'endrem':
            comment = False
        elif not comment and words[0].lower() != 'rem':
            yield words

def profiles(text):
    result = {}
    text = re.sub(r"//[^\n]*", "", text)
    for match in PROFILE.finditer(text):
        d = match.groupdict()
        name = d.pop('name')
        rest = d.pop('rest')
        if name in result:
            raise ValueError('Duplicate optical profile: '+name)
        entry = {k: float(v.removesuffix('f')) if k not in ('rect',) else v for k, v in d.items()}
        extras = [tok for tok in rest.split(',') if tok]
        entry['red_dot'] = len(extras) > 0 and extras[0] == 'true'
        entry['opaque_lens'] = len(extras) > 1 and extras[1] == 'true'
        entry['eu_brackets'] = len(extras) > 2 and extras[2] == 'true'
        entry['alt_factor'] = float(extras[3].removesuffix('f')) if len(extras) > 3 else 0.0
        entry['mod_only'] = len(extras) > 4 and extras[4] == 'true'
        result[name] = entry
    if not result:
        raise ValueError('No optical definitions found')
    return result

def weapon_records(archive, skip_backups=False):
    result = []
    for path in sorted(archive.namelist()):
        low = path.lower()
        if not low.startswith('handheld/') or not low.endswith('.tweak'):
            continue
        if skip_backups and '_backup' in Path(low).stem:
            continue
        lines = list(commands(archive.read(path).decode('latin1')))
        main = next((w[2].lower() for w in lines if len(w)>2 and w[0].lower()=='objecttemplate.activesafe' and w[1].lower()=='genericfirearm'), None)
        if not main:
            continue
        # Stop at the next object/template, before projectile and sound properties.
        props = {}
        started = False
        for w in lines:
            key = w[0].lower()
            if key == 'objecttemplate.activesafe':
                if started:
                    break
                started = True
                continue
            if started and key == 'objecttemplate.create':
                break
            if started:
                props.setdefault(key, []).append(w[1:])
        def values(key):
            return [v[0] for v in props.get('objecttemplate.'+key, []) if v]
        factors = [float(x) for x in values('zoom.addzoomfactor')]
        alt = values('weaponhud.altguiindex')
        result.append(dict(name=main, path=path, factors=factors,
                           zoom_lod=values('zoom.zoomlod'), alt=int(alt[0]) if alt else None,
                           geometry=values('geometry')))
    return result

def hud_routes(archive):
    nodes = {}
    for path in archive.namelist():
        if not path.lower().startswith('hud/hudsetup/weapons/') or not path.lower().endswith('.con'):
            continue
        current = None
        for w in commands(archive.read(path).decode('latin1')):
            key = w[0].lower()
            if key == 'hudbuilder.createsplitnode' and len(w)>2:
                current = w[2]
                nodes.setdefault(current, set())
            elif key.startswith('hudbuilder.create') or key == 'hudbuilder.setactiveobject':
                current = None
            elif current and key == 'hudbuilder.setnodelogicshowvariable' and len(w)>3 and w[2].lower()=='guiindex':
                if w[1].upper() in ('EQUAL', 'OR'):
                    nodes[current].add(int(w[3]))
    return nodes

def audit(records, definitions, huds, routed_nodes, routed_indices, include_mod_only=False):
    errors = []
    report = []
    seen = set()
    active_defs = {k: v for k, v in definitions.items() if include_mod_only or not v.get('mod_only')}
    for w in records:
        name = w['name']
        if name in seen:
            errors.append('Duplicate weapon template: '+name)
        seen.add(name)
        zooms = w['factors']
        row = dict(name=name, factors=zooms, alt_gui=w['alt'])
        if len(zooms)<2:
            row['coverage'] = 'native/no optical zoom'
            if name in active_defs:
                errors.append(name+': profile has no matching native zoom')
        elif name in IRON_SIGHTS and (not w['zoom_lod'] or w['zoom_lod'] == ['0']):
            row['coverage'] = 'native iron sights'
            if name in active_defs:
                errors.append(name+': iron-sight weapon unexpectedly gained an overlay')
        else:
            row['coverage'] = 'VR optic'
            d = active_defs.get(name)
            if not d:
                errors.append(name+': missing optical profile')
            else:
                alt_f = d.get('alt_factor', 0.0)
                matches = abs(d['factor']-zooms[1])<=0.0001 or (alt_f>0 and abs(alt_f-zooms[1])<=0.0001)
                if not matches:
                    errors.append(name+': native zoom factor mismatch')
            if w['zoom_lod'] != ['1']:
                errors.append(name+': unverified native zoom LOD')
            if not (d and d.get('red_dot') and w['alt'] == 52):
                if w['alt'] not in routed_indices:
                    errors.append(name+': missing optic HUD selector')
                roots = [node for node, indices in huds.items() if indices=={w['alt']} and node+'CullNode' in routed_nodes]
                row['hud_roots'] = roots
                if not roots:
                    errors.append(name+': no exact native zoom HUD root is routed')
        report.append(row)
    for name in active_defs.keys()-seen:
        errors.append(name+': optical profile absent from installed templates')
    return report, errors

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--game-dir', required=True, type=Path)
    parser.add_argument('--mod', default='bf2142')
    parser.add_argument('--mod-dir', type=Path)
    parser.add_argument('--source-root', type=Path, default=Path(__file__).resolve().parents[2])
    parser.add_argument('--report', type=Path)
    args = parser.parse_args()
    source = args.source_root/'src'/'bf2142'
    definitions = profiles((source/'GunOptics.cpp').read_text())
    routing = (source/'NativeCrosshair.cpp').read_text()
    routed_nodes = set(re.findall(r'"(\w+CullNode)"', routing))
    index_switch = re.search(r'bool OpticHud\(int index\)\{(.*?)\n', routing).group(1)
    routed_indices = {int(n) for n in re.findall(r'case (\d+):', index_switch)}
    stock = args.game_dir/'mods'/'bf2142'
    with zipfile.ZipFile(stock/'Objects'/'Weapons_server.zip') as z:
        records = weapon_records(z)
    with zipfile.ZipFile(stock/'Menu_server.zip') as z:
        huds = hud_routes(z)
    is_custom = args.mod_dir is not None or args.mod.lower() != 'bf2142'
    if is_custom:
        mod_dir = args.mod_dir if args.mod_dir is not None else args.game_dir/'mods'/args.mod
        merged = {r['name']: r for r in records}
        mod_weapons = mod_dir/'Objects'/'Weapons_server.zip'
        if mod_weapons.is_file():
            with zipfile.ZipFile(mod_weapons) as z:
                for r in weapon_records(z, skip_backups=True):
                    merged[r['name']] = r
        records = [merged[k] for k in sorted(merged)]
        for menu_rel in ('Menu_server.zip', 'Objects/Menu_server.zip', 'Objects/Menu_server_hudfix.zip'):
            menu_zip = mod_dir/menu_rel
            if menu_zip.is_file():
                with zipfile.ZipFile(menu_zip) as z:
                    huds.update(hud_routes(z))
    report, errors = audit(records, definitions, huds, routed_nodes, routed_indices, include_mod_only=is_custom)
    counts = {key: sum(w['coverage']==key for w in report) for key in sorted({w['coverage'] for w in report})}
    print(json.dumps(dict(mod=args.mod if not args.mod_dir else args.mod_dir.name, templates=len(report), coverage=counts, errors=errors), indent=2))
    if args.report:
        args.report.write_text(json.dumps(dict(counts=counts, weapons=report, errors=errors), indent=2)+'\n')
    return bool(errors)

if __name__ == '__main__':
    raise SystemExit(main())
