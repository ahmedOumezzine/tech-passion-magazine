#!/usr/bin/env python3
"""Verify prelaunch and publication guards in a temporary isolated copy."""
from pathlib import Path
import tempfile, shutil, subprocess, sys, json
root=Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as tmp:
    target=Path(tmp)/'site'
    shutil.copytree(root,target)
    data=json.loads((target/'editions.json').read_text(encoding='utf-8'))
    ed=data['editions'][0];ed['status']='planned'
    def write(): (target/'editions.json').write_text(json.dumps(data),encoding='utf-8')
    def build(): return subprocess.run([sys.executable,str(target/'tools/build.py')],capture_output=True,text=True)
    write();assert build().returncode==0
    html=(target/'docs'/f"editions/{ed['id']}/index.html").read_text(encoding='utf-8')
    assert 'Le PDF n’est pas encore disponible' in html and ' download>' not in html
    pdf=target/'docs'/ed['pdf'];pdf.unlink(missing_ok=True)
    ed['status']='published';write();assert build().returncode!=0, 'Missing PDF accepted'
    pdf.parent.mkdir(parents=True,exist_ok=True);pdf.write_bytes(b'not a PDF');assert build().returncode!=0, 'Invalid header accepted'
    # Synthetic header only, to test activation logic. Never included in delivery.
    pdf.write_bytes(b'%PDF-1.4\n% synthetic test header\n');assert build().returncode==0
    html=(target/'docs'/f"editions/{ed['id']}/index.html").read_text(encoding='utf-8')
    assert 'Télécharger le PDF' in html and ' download>' in html
    print('OK : pré-lancement sans téléchargement, refus PDF absent ou en-tête invalide, activation après présence d’un fichier à en-tête PDF. Test isolé, aucun PDF fictif dans le site livré.')
