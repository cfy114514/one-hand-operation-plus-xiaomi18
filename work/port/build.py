import re,sys,os,subprocess as sp,zipfile,shutil,struct,pathlib,glob,time
from pathlib import Path
root=Path(__file__).parent.resolve();os.chdir(root)
os.environ['JAVA_HOME']=r'C:\Program Files\Android\Android Studio\jbr';J=Path(os.environ['JAVA_HOME'])/'bin';sdk=Path(r'E:\AndroidSdk\build-tools\37.0.0'); android=Path(r'E:\AndroidSdk\platforms\android-37.0\android.jar'); smali=Path('orig/smali'); P='com/samsung/android/sidegesturepad/'
def run(*a):
 r=sp.run(list(map(str,a)),stdout=sp.PIPE,stderr=sp.STDOUT)
 if r.returncode or b'error:' in r.stdout or b'mismatched input' in r.stdout or b'Invalid register' in r.stdout:print(r.stdout.decode('utf8','replace')[:1400]);sys.exit(1)
 return r.stdout
if not Path('source.zip').exists():
 with zipfile.ZipFile('source.zip','w',zipfile.ZIP_DEFLATED) as z:
  for file in smali.rglob('*.smali'):z.write(file,file.relative_to(smali))
z=zipfile.ZipFile('source.zip'); changes={}
def load(name):
 name=name.replace('@',P);return changes.get(name) or z.read(name+'.smali').decode().replace('\r\n','\n')
def save(name,s):changes[name.replace('@',P)]=s
def replace(name,old,new):
 s=load(name); assert old in s,(name,old);save(name,s.replace(old,new))
def method(name,signature,body):
 s=load(name);pat=r'(?ms)(^\.method [^\n]*? '+re.escape(signature)+r'\n).*?^\.end method';t,n=re.subn(pat,lambda m:m[1]+'    '+body.strip()+'\n.end method',s);assert n==1,(name,signature);save(name,t)
for file in z.namelist():
 name=file[:-6];s=z.read(file).decode().replace('\r\n','\n')
 if not any(p in s for p in ['->sem','->SEM_','Landroid/os/Sem','Landroid/app/Sem','Lcom/samsung/android/feature/','SemBlurInfo']):continue
 s=re.sub(r'sget (\w+), Landroid/os/Build\$VERSION;->SEM_PLATFORM_INT:I',r'const/16 \1, 0x0',s)
 s=re.sub(r'sget-object (\w+), Landroid/os/UserHandle;->SEM_OWNER:Landroid/os/UserHandle;',r'invoke-static {}, Landroid/os/Process;->myUserHandle()Landroid/os/UserHandle;\n    move-result-object \1',s)
 s=re.sub(r'iget (\w+), \w+, Landroid/content/res/Configuration;->sem(?:DesktopModeEnabled|DisplayDeviceType):I',r'const/16 \1, 0x0',s)
 s=s.replace('Landroid/os/SemSystemProperties;->get(Ljava/lang/String;)Ljava/lang/String;', 'Lport/Compat;->property(Ljava/lang/String;)Ljava/lang/String;')
 s=s.replace('Lcom/samsung/android/feature/SemFloatingFeature;','Lport/Features;')
 s=s.replace('Landroid/app/SemStatusBarManager;','Lport/Panel;')
 s=s.replace('Landroid/view/SemBlurInfo','Lport/Blur')
 s=s.replace('Landroid/app/KeyguardManager;->semIsKeyguardShowingAndNotOccluded()', 'Landroid/app/KeyguardManager;->isKeyguardLocked()')
 s=s.replace('Landroid/media/AudioManager;->semGetRingerModeInternal()', 'Landroid/media/AudioManager;->getRingerMode()')
 s=re.sub(r'invoke-static \{\}, Landroid/(?:os/UserHandle|app/ActivityManager);->semGet(?:MyUserId|CurrentUser|CallingUserId)\(\)I',r'invoke-static {}, Lport/Compat;->userId()I',s)
 s=s.replace('Landroid/os/UserHandle;->semOf(I)','Lport/Compat;->user(I)')
 s=re.sub(r'invoke-virtual \{(\w+), (\w+), \w+\}, Landroid/content/Context;->semStartServiceAsUser\(Landroid/content/Intent;Landroid/os/UserHandle;\)',r'invoke-virtual {\1, \2}, Landroid/content/Context;->startService(Landroid/content/Intent;)',s)
 s=re.sub(r'invoke-static \{(\w+), (\w+), (\w+), \w+\}, Landroid/provider/Settings\$System;->sem(Get|Put)IntForUser\(Landroid/content/ContentResolver;Ljava/lang/String;II\)(.)',lambda m:'invoke-static {'+', '.join(m.groups()[:3])+'}, Landroid/provider/Settings$System;->'+m[4].lower()+'Int(Landroid/content/ContentResolver;Ljava/lang/String;I)'+m[5],s)
 s=re.sub(r'invoke-[^\n]+->sem(?:SetBackgroundBlurEnabled|SetProcessImportant|SetLaunchOverTargetTask|SetDisplayId|SetBlurInfo|SetMode)\([^\n]+\)V','nop',s)
 s=re.sub(r'invoke-virtual \{(\w+), (\w+), \w+\}, Landroid/content/pm/PackageManager;->semGet(Activity|Application)IconForIconTray\(([^)]+);I\)',r'invoke-virtual {\1, \2}, Landroid/content/pm/PackageManager;->get\3Icon(\4;)',s)
 s=re.sub(r'invoke-virtual \{\w+, (\w+), \w+\}, Landroid/content/pm/PackageManager;->semGetDrawableForIconTray\(Landroid/graphics/drawable/Drawable;I\)',r'invoke-static {\1}, Lport/Compat;->icon(Landroid/graphics/drawable/Drawable;)',s)
 save(name,s)
method('n6/y','a1(Landroid/content/Context;)Z','''.locals 1
    invoke-static {p0}, Lport/Compat;->supported(Landroid/content/Context;)Z
    move-result v0
    return v0''')
replace('n6/y','const-class v1, Lport/Panel;','const-class v1, Lport/Panel;')
s=load('n6/y');s,n=re.subn(r'(?s)const-class v1, Lport/Panel;.*?check-cast p1, Lport/Panel;',r'new-instance p1, Lport/Panel;\n    invoke-direct {p1}, Lport/Panel;-><init>()V',s);assert n==1;save('n6/y',s)
replace('@SGPApplication','invoke-super {p0}, Landroid/app/Application;->onCreate()V','invoke-super {p0}, Landroid/app/Application;->onCreate()V\n    invoke-static {p0}, Lport/Compat;->init(Landroid/app/Application;)V')
if Path('more.py').exists():exec(Path('more.py').read_text(encoding='utf8'))
for name,s in changes.items():
 f=smali/(name+'.smali');f.write_text(s,encoding='utf8')
import concurrent.futures as cf
def asm():
 Path('classes.dex').unlink(missing_ok=True)
 result=run(J/'java.exe','-Xmx1600m','-jar',r'D:\crb_340\Binaries\apktool\smali.jar','a','-a','34','-j','8',smali,'-o','classes.dex')
 if not Path('classes.dex').is_file():raise Exception(result[:500])
def java():
 Path('java').mkdir(exist_ok=True);Path('d8').mkdir(exist_ok=True)
 run(J/'javac.exe','-encoding','UTF-8','--release','17','-classpath',android,'-d','java',*glob.glob('*.java'))
 run(sdk/'d8.bat','--min-api','34','--lib',android,'--output','d8',*glob.glob('java/port/*.class'))
with cf.ThreadPoolExecutor(2) as ex:list(ex.map(lambda f:f(),[asm,java]))
m=bytearray(Path('orig/AndroidManifest.xml').read_bytes());base=8;cnt=struct.unpack_from('<I',m,16)[0];pos=base+struct.unpack_from('<I',m,28)[0]
def rename(a,b):
 i=m.index(a.encode('utf-16le'),pos);assert len(b)<=len(a) and struct.unpack_from('<H',m,i-2)[0]==len(a);struct.pack_into('<H',m,i-2,len(b));m[i:i+len(a)*2]=b.encode('utf-16le').ljust(len(a)*2,b'\x00')

if Path('manifest.py').exists():exec(Path('manifest.py').read_text(encoding='utf8'))
with zipfile.ZipFile('../../outputs/OneHandOperationPlus-9.3.13.0-S23.apk') as orig,zipfile.ZipFile('unsigned.apk','w') as out:
 for entry in orig.infolist():
  path=entry.filename
  if path.startswith(('META-INF/','assets/dexopt/','SEC-INF/')) or path in ('classes.dex','AndroidManifest.xml'):continue
  out.writestr(entry,orig.read(entry))
 out.writestr('AndroidManifest.xml',m);out.write('classes.dex');out.write('d8/classes.dex','classes2.dex')
run(sdk/'zipalign.exe','-f','-P','16','4','unsigned.apk','aligned.apk')
run(sdk/'apksigner.bat','sign','--ks',Path.home()/'.android/debug.keystore','--ks-key-alias','androiddebugkey','--ks-pass','pass:android','--out','port.apk','aligned.apk')
print('built',len(changes),Path('port.apk').stat().st_size)
