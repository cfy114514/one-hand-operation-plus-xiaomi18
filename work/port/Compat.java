package port;
import android.app.*;
import android.content.*;
import android.os.*;
import android.graphics.drawable.Drawable;
public class Compat {
 public static Application app;
 public static boolean supported(Context context) {return Build.VERSION.SDK_INT>=34 && context!=null;}
 public static int userId(){return android.os.Process.myUid()/100000;}
 public static UserHandle user(int id){return UserHandle.getUserHandleForUid(id*100000);}
 public static Drawable icon(Drawable d){return d;}
 public static String property(String key){return System.getProperty(key,"");}
 public static int accent(Context c){return c.getResources().getConfiguration().isNightModeActive()?0xff9bc7ff:0xff0065c8;}
 private static java.lang.ref.WeakReference<android.view.View> handle=new java.lang.ref.WeakReference<>(null);
 public static void touched(android.view.View v){if(handle.get()!=v)handle=new java.lang.ref.WeakReference<>(v);}
 public static void haptic(android.view.View source,boolean custom,int duration){
  android.view.View target=source!=null&&source.isAttachedToWindow()?source:handle.get();
  if(target==null||!target.isAttachedToWindow())return;
  if(Looper.myLooper()!=target.getHandler().getLooper()){
   target.post(()->haptic(target,custom,duration));return;
  }
  if(custom){
   if(duration>0 && android.provider.Settings.System.getInt(app.getContentResolver(),"haptic_feedback_enabled",1)!=0){
    app.getSystemService(VibratorManager.class).getDefaultVibrator().vibrate(VibrationEffect.createOneShot(duration,VibrationEffect.DEFAULT_AMPLITUDE),VibrationAttributes.createForUsage(VibrationAttributes.USAGE_TOUCH));
   }
  }else{
   boolean sent=target.performHapticFeedback(android.view.HapticFeedbackConstants.LONG_PRESS);
   android.util.Log.i("SGPPort","LONG_PRESS result="+sent);
  }
 }
 public static void init(Application a){
  app=a;
  SharedPreferences p=a.getSharedPreferences("sidegesturepad_prefs",0);
  if(!p.contains("port_system_haptics"))p.edit().putBoolean("port_system_haptics",true).putInt("use_custom_haptic",0).apply();
  if(!p.contains("use_system_gesture"))p.edit().putInt("use_system_gesture",1).apply();
  if (!p.contains("handler_config")) {
   String h=",true,16777215,50,35,50,50,false,true,key_back,key_recent,key_home,group_control_panel,fast_action,task_switcher;";
   p.edit().putString("handler_config","left"+h+"right"+h).putString("arrow_animation_style","curve_style").putInt("fluid_fill_color",-15066598).putInt("fluid_arrow_color",-3355444).putInt("fluid_stroke_color",-12763843).putInt("use_quick_vibration",1).putInt("handler_vibration",5).putInt("swipe_distance",20).putInt("handler_left_sensitivity",40).putInt("handler_right_sensitivity",40).apply();
  }
 }
}
