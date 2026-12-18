"""Set app.xml Application to ARC Platform0 and drop template revision info. Usage: python3 clean_office.py FILE..."""
import sys, zipfile, shutil, re
for path in sys.argv[1:]:
    tmp = path + ".tmp"
    with zipfile.ZipFile(path) as zin, zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zout:
        for it in zin.infolist():
            data = zin.read(it.filename)
            if it.filename == "docProps/app.xml":
                data = re.sub(rb"<Application>[^<]*</Application>", b"<Application>ARC Platform0</Application>", data)
                data = re.sub(rb"<AppVersion>[^<]*</AppVersion>", b"", data)
                data = re.sub(rb"<Company>[^<]*</Company>", b"", data)
                data = re.sub(rb"<Template>[^<]*</Template>", b"", data)
                data = re.sub(rb"<TotalTime>[^<]*</TotalTime>", b"<TotalTime>0</TotalTime>", data)
            zout.writestr(it, data)
    shutil.move(tmp, path)
    print("cleaned", path)
