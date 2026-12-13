for name in list(changes)+['a5/i','r5/f']:
 s=load(name).replace('->semConfigure:', '->configure:').replace('->semGetFineVolume(', '->getStreamVolume(').replace('->semSetFineVolume(', '->setStreamVolume(')
 s=s.replace('Lcom/samsung/android/app/SemMultiWindowManager;', 'Lport/Multi;').replace('Lcom/samsung/android/app/SemDualAppManager;', 'Lport/Multi;')
 for call,val in [('semGetSupportedVibrationType','0'),('semGetMinimumScreenBrightnessSetting','1'),('semGetMaximumScreenBrightnessSetting','255'),('semIsInputMethodShown','0'),('semForceHideSoftInput','0')]:
  s=re.sub(r'invoke-virtual \{\w+\}, Landroid/[^;]+;->'+call+r'\(\)[IZ]\s+(?:\.line \d+\s+)*move-result (\w+)',r'const/16 \1, '+val,s)
 s=re.sub(r'(?s)const-class v4, Lcom/samsung/android/desktopmode/SemDesktopModeManager;.*?->enabled:I','const/4 v3, 0x0\n    const/4 v4, 0x1',s)
 s=re.sub(r'invoke-virtual \{v4\}, Landroid/app/ActivityManager\$RunningAppProcessInfo;->semGetProcessState\(\)I',r'invoke-static {v4}, Lport/Multi;->state(Landroid/app/ActivityManager$RunningAppProcessInfo;)I',s)
 save(name,s)

# Samsung's policy key has no consumer on HyperOS. Only the handle requests exclusion.
for name in ('n6/y','r5/f','r5/l','@SGPService'):
 s=load(name)
 for part in re.findall(r'(?ms)^\.method .*?^\.end method',s):
  if '"navigation_bar_gesture_disabled_by_policy"' in part and 'Global;->putInt' in part:
   cleaned,n=re.subn(r'invoke-static \{[^}]+\}, Landroid/provider/Settings\$Global;->putInt\([^\n]+','nop',part);assert n==1
   s=s.replace(part,cleaned)
 save(name,s)
replace('@settings/SGPSettingsActivity','invoke-super {p0}, Landroid/app/Activity;->onPostResume()V','invoke-super {p0}, Landroid/app/Activity;->onPostResume()V\n    invoke-static {p0}, Lport/Navigation;->ready(Landroid/app/Activity;)V')
def inject(name,sig,code):
 s,n=re.subn(r'(?m)(^\.method .+ '+re.escape(sig)+r'\n\s*\.\w+ \d+\n)',lambda m:m[1]+code+'\n',load(name));assert n==1;save(name,s)
inject('@SGPService','onStartCommand(Landroid/content/Intent;II)I','''    invoke-static {}, Lport/Navigation;->available()Z
    move-result v0
    if-nez v0, :port_active
    move-object/from16 v1, p0
    invoke-virtual {v1}, Landroid/app/Service;->stopSelf()V
    const/4 v0, 0x2
    return v0
    :port_active''')
for name,reg,field in [('m6/f','v9','v1, Lm6/f;->s'),('r5/f','v2','v9, Lm6/l;->b')]:
 old='iput-object '+reg+', '+field+':Landroid/view/WindowManager;'
 replace(name,old,'invoke-static {}, Lport/Navigation;->windows()Landroid/view/WindowManager;\n    move-result-object '+reg+'\n    '+old)
 replace(name,'const/16 v15, 0xa29','const/16 v15, 0x7f0')
inject('r5/f','V(Ljava/lang/String;IILandroid/graphics/Point;Landroid/graphics/Point;)Z','''    move-object/from16 v2, p1
    if-eqz v2, :port_regular
    invoke-static {v2}, Lport/Navigation;->navigation(Ljava/lang/String;)Z
    move-result v6
    if-eqz v6, :port_regular
    return v6
    :port_regular''')

replace('@SGPService','invoke-static {v0}, Ln5/a;->x(Lcom/samsung/android/sidegesturepad/SGPService;)V','nop')
method('n6/y','b1()Z','''.locals 1
    invoke-static {}, Lport/Navigation;->bars()Z
    move-result v0
    return v0''')
s=load('n6/y');s=re.sub(r'(?s)check-cast v0, Lcom/samsung/android/knox/SemPersonaManager;.*?->getFocusedKnoxId\(\)I','invoke-static {}, Lport/Compat;->userId()I',s);save('n6/y',s)
# The Samsung Edge Panel provider is absent, even on SDK 36+.
replace('@SGPService','if-eqz v0, :cond_3c\n','goto :cond_3c\n')
method('n6/y','x0()Z','''.locals 1
    const/4 v0, 0x0
    return v0''')
# Keep Samsung's exact region calculation. Submit its result via the public surface API.
replace('m6/f','OnComputeInternalInsetsListener','OnGlobalLayoutListener')
for name,field in [('n5/e','g'),('n5/f','h')]:
 replace(name,'OnComputeInternalInsetsListener','OnGlobalLayoutListener')
 replace(name,'onComputeInternalInsets(Landroid/view/ViewTreeObserver$InternalInsetsInfo;)V','onGlobalLayout()V')
 method(name,'onGlobalLayout()V',f'''.locals 2
    iget-object v0, p0, L{name};->a:Ln5/g;
    iget-object v0, v0, Ln5/g;->{field}:Ll0/e;
    new-instance v1, Landroid/graphics/Region;
    invoke-direct {{v1}}, Landroid/graphics/Region;-><init>()V
    invoke-virtual {{v0, v1}}, Ll0/e;->O(Landroid/graphics/Region;)V
    iget-object v0, v0, Ll0/e;->e:Ljava/lang/Object;
    check-cast v0, Lm6/f;
    iget-object v0, v0, Lm6/f;->c:Landroid/view/View;
    invoke-static {{v0, v1}}, Lport/Navigation;->region(Landroid/view/View;Landroid/graphics/Region;)V
    return-void''')
# One UI uses colorPrimaryDark for links. HyperOS maps it to a near-white background.
inject('o8/e0','w(Landroid/content/Context;I)I','''    const v0, 0x1010434
    if-ne p1, v0, :port_other_color
    invoke-static {p0}, Lport/Compat;->accent(Landroid/content/Context;)I
    move-result v0
    return v0
    :port_other_color''')
replace('o8/e0','.method public static w(Landroid/content/Context;I)I\n    .locals 0','.method public static w(Landroid/content/Context;I)I\n    .locals 1')
# Xiaomi drops input to zero-alpha windows. Apply idle transparency to the drawing instead.
replace('m6/f','iput v14, v5, Landroid/view/WindowManager$LayoutParams;->alpha:F','''iget-object v13, p0, Lm6/f;->c:Landroid/view/View;
    invoke-virtual {v13, v14}, Landroid/view/View;->setAlpha(F)V
    const/high16 v14, 0x3f800000
    iput v14, v5, Landroid/view/WindowManager$LayoutParams;->alpha:F''')
method('n6/y','A0(Landroid/content/Context;)Z','''.locals 1
    const-string v0, "vibrator"
    invoke-virtual {p0, v0}, Landroid/content/Context;->getSystemService(Ljava/lang/String;)Ljava/lang/Object;
    move-result-object v0
    check-cast v0, Landroid/os/Vibrator;
    invoke-virtual {v0}, Landroid/os/Vibrator;->hasVibrator()Z
    move-result v0
    return v0''')
method('n6/y','b2(Landroid/view/View;)V','''.locals 2
    iget-object v0, p0, Ln6/y;->J:Ln6/c;
    iget v1, v0, Ln6/c;->u:I
    iget-boolean v0, v0, Ln6/c;->c:Z
    invoke-static {p1, v0, v1}, Lport/Compat;->haptic(Landroid/view/View;ZI)V
    return-void''')
inject('b6/a','a(Landroid/view/View;Landroid/view/MotionEvent;)Z','''    invoke-static/range {p1 .. p1}, Lport/Compat;->touched(Landroid/view/View;)V''')
