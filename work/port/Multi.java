package port;
import android.app.ActivityManager.RunningAppProcessInfo;
public class Multi {
 public int getMode(){return 0;}
 public int getSupportedModes(android.content.pm.ResolveInfo info){return 0;}
 public static boolean isDualAppId(int id){return false;}
 public static int getDualAppProfileId(){return -1;}
 public static int state(RunningAppProcessInfo p){return p.importance==100?2:10;}
}
