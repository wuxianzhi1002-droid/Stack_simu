from pathlib import Path
import hashlib,json
import cadquery as cq

ROOT=Path(__file__).resolve().parent

def official_or_proxy(component_id,proxy,registry_path=None):
    path=Path(registry_path) if registry_path else ROOT/'official_registry.json'
    entry=json.loads(path.read_text(encoding='utf-8'))['models'].get(component_id)
    if entry is None:
        proxy.notes.append('No official STEP registered: dimension-driven proxy, NOT a supplier model.')
        return proxy
    file=(path.parent/entry['file']).resolve()
    if not entry['alignment_verified']: raise ValueError(f'{component_id}: native datum alignment not verified')
    if not entry['manufacturer_url'].startswith('https://'): raise ValueError('Supplier provenance URL required')
    if hashlib.sha256(file.read_bytes()).hexdigest()!=entry['sha256']: raise ValueError('Official STEP checksum mismatch')
    shape=cq.importers.importStep(str(file)).val()
    transform=cq.Location(tuple(entry['native_to_part_translation_mm']),tuple(entry['native_to_part_rotation_deg']))
    proxy.shape=shape.moved(transform)
    proxy.evidence='official_STEP_registered_aligned'
    proxy.notes.append(f"Official STEP SHA256 {entry['sha256']}; source {entry['manufacturer_url']}")
    return proxy
