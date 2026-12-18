"""Open-and-parse test + privacy metadata check for every file in the given folders."""
import os, sys, zipfile, glob, subprocess, xml.dom.minidom as M, cairosvg
bad=[]; n={}
for root in sys.argv[1:]:
  for f in glob.glob(os.path.join(root,'**','*'), recursive=True):
    if os.path.isdir(f): continue
    e=f.rsplit('.',1)[-1].lower(); n[e]=n.get(e,0)+1
    try:
        if e=='pdf':
            r=subprocess.run(['pdfinfo',f],capture_output=True,text=True); assert r.returncode==0, r.stderr
            for l in r.stdout.splitlines():
                if l.split(':')[0] in ('Author','Creator') and 'ARC Platform0' not in l: bad.append((f,l))
            subprocess.run(['pdftoppm','-r','5','-png','-f','1','-l','1',f,'/tmp/w/t'],check=True,capture_output=True)
        elif e=='svg': cairosvg.svg2png(url=f, write_to='/tmp/w/t.png')
        elif e in('idml','pptx','docx','xlsx'):
            z=zipfile.ZipFile(f)
            if e=='idml': assert z.namelist()[0]=='mimetype'
            for nm in z.namelist():
                if nm.endswith(('.xml','.rels')): M.parseString(z.read(nm))
                if nm.endswith('.xml') and b'x000B' in z.read(nm): bad.append((f,'x000B in '+nm))
            for nm in z.namelist():
                if 'docProps/' in nm:
                    t=z.read(nm).decode('utf8','ignore')
                    if 'python' in t.lower() or 'Microsoft' in t: bad.append((f,nm))
        elif e=='zip':
            z=zipfile.ZipFile(f); assert z.testzip() is None
    except Exception as ex: bad.append((f,repr(ex)[:200]))
  r=subprocess.run(['grep','-rlaiE',os.environ.get('PRIVATE_PATTERN','/tmp/|/home/|root@|C:\\\\Users'),root],capture_output=True,text=True)
  if r.stdout.strip(): bad.append(('personal-strings',r.stdout))
print(n); print('\n'.join(map(str,bad)) or 'ALL OK')
