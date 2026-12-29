package peque.kid;
import android.accessibilityservice.AccessibilityService;
import android.content.Context;
import android.os.Handler;
import android.view.KeyEvent;
import android.view.accessibility.AccessibilityEvent;

/** Button filter. Holding Start for 2 s returns to the covers; during a game, buttons that open menus do nothing. Never stores or sends key presses. */
public class Guardia extends AccessibilityService {
    final Handler h = new Handler(); boolean start, select; static boolean viva;
    final Runnable salir = new Runnable() { public void run() { inicio(); } };
    void inicio() { performGlobalAction(GLOBAL_ACTION_HOME); try { startActivity(new android.content.Intent(this, Inicio.class).addFlags(android.content.Intent.FLAG_ACTIVITY_NEW_TASK)); } catch (RuntimeException e) { } }
    final android.content.BroadcastReceiver apagada = new android.content.BroadcastReceiver() { public void onReceive(Context c, android.content.Intent i) { start = select = false; h.removeCallbacks(salir); if (getSharedPreferences("g", 0).getBoolean("a", false)) { adulto(Guardia.this, false); inicio(); } } };
    protected void onServiceConnected() { viva = true; registerReceiver(apagada, new android.content.IntentFilter(android.content.Intent.ACTION_SCREEN_OFF)); }
    public void onDestroy() { viva = false; try { unregisterReceiver(apagada); } catch (RuntimeException e) { } super.onDestroy(); }
    static void jugando(Context c, boolean si) { c.getSharedPreferences("g", 0).edit().putBoolean("j", si).commit(); }
    static void adulto(Context c, boolean si) { c.getSharedPreferences("g", 0).edit().putBoolean("a", si).commit(); }
    /** If a screen appears that is neither kid mode nor the game (and no adult opened it), go back to the covers. */
    public void onAccessibilityEvent(AccessibilityEvent e) {
        if (e.getEventType() != AccessibilityEvent.TYPE_WINDOW_STATE_CHANGED || e.getPackageName() == null || getSharedPreferences("g", 0).getBoolean("a", false)) return;
        String p = e.getPackageName().toString(), c = String.valueOf(e.getClassName());
        boolean menuJuego = c.contains("LocalGameSettingDialog") || c.contains("GameMenuDialog"), recientes = c.contains("Recents");
        if (menuJuego || recientes || !(p.equals("peque.kid") || p.equals(Inicio.EMU) || p.equals("android") || p.equals("com.android.systemui"))) inicio();
    }
    public void onInterrupt() {}
    protected boolean onKeyEvent(KeyEvent e) {
        int k = e.getKeyCode(); if (k == 197) k = KeyEvent.KEYCODE_BUTTON_START; if (k == 196) k = KeyEvent.KEYCODE_BUTTON_SELECT; boolean baja = e.getAction() == KeyEvent.ACTION_DOWN;
        if (k == KeyEvent.KEYCODE_BUTTON_START) {
            if (!baja) { start = false; h.removeCallbacks(salir); return false; }
            if (!start) { start = true; h.removeCallbacks(salir); h.postDelayed(salir, 2000); }
            return select && juega(); // Start+Select would open the emulator menu
        }
        if (k == KeyEvent.KEYCODE_BUTTON_SELECT) { select = baja; return baja && start && juega(); }
        if (k == KeyEvent.KEYCODE_HOME) { if (!baja) performGlobalAction(GLOBAL_ACTION_HOME); return true; } // no recent apps on long press
        if (k == KeyEvent.KEYCODE_APP_SWITCH || k == KeyEvent.KEYCODE_ASSIST || k == KeyEvent.KEYCODE_SEARCH) return true;
        if (k == KeyEvent.KEYCODE_BACK || k == KeyEvent.KEYCODE_MENU || k == KeyEvent.KEYCODE_BUTTON_MODE || k == KeyEvent.KEYCODE_SOFT_RIGHT) return juega();
        return false;
    }
    boolean juega() { return getSharedPreferences("g", 0).getBoolean("j", false); }
}
