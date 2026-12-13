package port;
import android.accessibilityservice.*;
import android.app.*;
import android.content.*;
import android.graphics.Rect;
import android.os.*;
import android.provider.Settings;
import android.util.Log;
import android.view.*;
import android.view.accessibility.AccessibilityEvent;
import java.lang.ref.WeakReference;
import java.util.WeakHashMap;
import android.graphics.Region;

public final class Navigation extends AccessibilityService {
 private static Navigation active;
 private static WeakReference<Activity> screen=new WeakReference<>(null);
 private static boolean prompted;
 private static final String ENABLED="sidegesturepad_enabled";
 private static boolean enabled(){return Compat.app.getSharedPreferences("sidegesturepad_prefs",0).getBoolean(ENABLED,false);}
 private Intent gestures(){return new Intent("com.samsung.action.SIDEGESTUREPAD_SERVICE").setClassName(this,getPackageName()+".SGPService");}
 @Override protected void onServiceConnected(){
  AccessibilityServiceInfo info=new AccessibilityServiceInfo();
  info.eventTypes=0;info.feedbackType=AccessibilityServiceInfo.FEEDBACK_GENERIC;setServiceInfo(info);
  active=this;
  if(enabled())startService(gestures().putExtra("option","start"));
  Log.i("SGPPort","Navigation connected");
 }
 @Override public void onAccessibilityEvent(AccessibilityEvent event){}
 @Override public void onInterrupt(){}
 @Override public boolean onUnbind(Intent intent){active=null;stopService(gestures());return super.onUnbind(intent);}
 public static void ready(Activity a){
  screen=new WeakReference<>(a);
  a.getWindow().getDecorView().postDelayed(Navigation::guide,450);
 }
 public static void guide(){
  Activity a=screen.get();
  if(active!=null||prompted||a==null||!a.hasWindowFocus()||a.isFinishing()||!enabled())return;
  prompted=true;
  new AlertDialog.Builder(a).setTitle("开启左右边缘手势").setMessage("请在无障碍设置的“已下载的应用”中开启 One Hand Operation +，让两侧手势在其他应用中生效。手势服务不读取屏幕内容。")
   .setNegativeButton("稍后",null).setPositiveButton("去设置",(d,w)->a.startActivity(new Intent(Settings.ACTION_ACCESSIBILITY_SETTINGS))).show();
 }
 public static boolean bars(){return active==null||windows().getCurrentWindowMetrics().getWindowInsets().isVisible(WindowInsets.Type.statusBars());}
 public static boolean available(){
  if(active!=null)return true;
  guide();return false;
 }
 public static WindowManager windows(){return active.getSystemService(WindowManager.class);}
 private static final WeakHashMap<AttachedSurfaceControl,Region> regions=new WeakHashMap<>();
 public static void region(View v,Region region){
  AttachedSurfaceControl surface=v.getRootSurfaceControl();
  if(surface==null||region.equals(regions.get(surface)))return;
  regions.put(surface,new Region(region));
  surface.setTouchableRegion(region);
  android.graphics.RegionIterator it=new android.graphics.RegionIterator(region);
  java.util.List<Rect> boxes=new java.util.ArrayList<>();
  Rect box=new Rect();
  while(it.next(box))boxes.add(new Rect(box));
  if(!boxes.equals(v.getSystemGestureExclusionRects()))v.setSystemGestureExclusionRects(boxes);
 }
 public static boolean navigation(String key){
  int action;
  switch(key){case "key_back":action=GLOBAL_ACTION_BACK;break;case "key_home":action=GLOBAL_ACTION_HOME;break;case "key_recent":action=GLOBAL_ACTION_RECENTS;break;default:return false;}
  boolean ok=active!=null && active.performGlobalAction(action);
  Log.i("SGPPort",key+" result="+ok);return true;
 }
}
