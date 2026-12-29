package peque.kid;
import android.app.Activity;
import android.content.*;
import android.graphics.*;
import android.graphics.drawable.*;
import android.net.Uri;
import android.os.*;
import android.util.LruCache;
import android.view.*;
import android.widget.*;
import java.io.*;
import java.util.*;

/** The only screen: a grid of covers. A opens a game; leaving it returns here. */
public class Inicio extends Activity {
    static final String SD = "/storage/sdcard1";
    static final String EMU = "com.xugame.gameconsole", MENU = "com.xugame.gameconsoleMenu";
    static final int[] CLAVE = {19,19,20,20}; // adult access: hold L1 and R1, press up, up, down, down
    boolean l1, r1; static final java.util.concurrent.Executor LECTOR = java.util.concurrent.Executors.newFixedThreadPool(2);
    static class Juego { String tipo, ruta, nombre; }
    final List<Juego> juegos = new ArrayList<Juego>();
    final Handler h = new Handler(Looper.getMainLooper());
    GridView grid; TextView titulo, aviso; int paso; long ultimo;
    LruCache<String,Bitmap> cache = new LruCache<String,Bitmap>(24 << 20) { protected int sizeOf(String k, Bitmap b) { return b.getByteCount(); } };
    final Runnable reintento = new Runnable() { public void run() { cargar(); } };

    /** Fully closes the previous game; otherwise the emulator keeps showing it when another one opens. */
    final Runnable cerrar = new Runnable() { public void run() { ((android.app.ActivityManager) getSystemService(ACTIVITY_SERVICE)).killBackgroundProcesses(EMU); } };

    protected void onCreate(Bundle b) {
        super.onCreate(b);
        // On a crash, restart silently: a "has stopped" dialog could remove kid mode as the home screen.
        Thread.setDefaultUncaughtExceptionHandler(new Thread.UncaughtExceptionHandler() { public void uncaughtException(Thread t, Throwable e) { android.util.Log.e("ModoKid", "fallo", e); android.os.Process.killProcess(android.os.Process.myPid()); } });
        LinearLayout l = new LinearLayout(this); l.setOrientation(LinearLayout.VERTICAL);
        l.setBackground(new GradientDrawable(GradientDrawable.Orientation.TOP_BOTTOM, new int[]{0xFF1B4F9C, 0xFF0B1E44}));
        aviso = new TextView(this); aviso.setTextColor(Color.WHITE); aviso.setTextSize(26); aviso.setGravity(Gravity.CENTER);
        l.addView(aviso, new LinearLayout.LayoutParams(-1, 0, 1));
        grid = new GridView(this); grid.setNumColumns(3); grid.setVerticalSpacing(8); grid.setHorizontalSpacing(8); grid.setPadding(12, 12, 12, 4);
        grid.setClipToPadding(false); grid.setVerticalScrollBarEnabled(false);
        GradientDrawable s = new GradientDrawable(); s.setColor(0xFFFFC400); s.setCornerRadius(12); grid.setSelector(s);
        grid.setAdapter(ad);
        grid.setOnItemClickListener(new AdapterView.OnItemClickListener() { public void onItemClick(AdapterView<?> p, View v, int i, long id) { abrir(i); } });
        grid.setOnItemSelectedListener(new AdapterView.OnItemSelectedListener() {
            public void onItemSelected(AdapterView<?> p, View v, int i, long id) { if (i >= 0 && i < juegos.size()) titulo.setText(juegos.get(i).nombre); }
            public void onNothingSelected(AdapterView<?> p) {} });
        l.addView(grid, new LinearLayout.LayoutParams(-1, 0, 1));
        titulo = new TextView(this); titulo.setTextColor(Color.WHITE); titulo.setTextSize(24); titulo.setSingleLine(); titulo.setGravity(Gravity.CENTER);
        l.addView(titulo, new LinearLayout.LayoutParams(-1, 46));
        setContentView(l);
    }
    protected void onResume() { super.onResume(); ultimo = SystemClock.elapsedRealtime(); paso = 0; l1 = r1 = false; Guardia.jugando(this, false); h.postDelayed(cerrar, 2500); h.removeCallbacks(revisar); h.postDelayed(revisar, 6000);
        if (!juegos.isEmpty() && !new File(juegos.get(0).ruta).exists()) juegos.clear();
        cargar();
        Guardia.adulto(this, false); proteger();
        String s = android.provider.Settings.Secure.getString(getContentResolver(), "enabled_accessibility_services");
        if (s == null || !s.contains("peque.kid")) Toast.makeText(this, txt("Adult: button protection is off", "Adulto: falta activar la protección de botones"), 1).show();
    }
    protected void onPause() { super.onPause(); h.removeCallbacks(reintento); h.removeCallbacks(cerrar); h.removeCallbacks(revisar); int i = grid.getSelectedItemPosition(); if (i >= 0) getPreferences(0).edit().putInt("pos", i).commit(); }

    void cargar() {
        File f = new File(SD + "/games/recommend/recommend.txt");
        if (juegos.isEmpty() && f.canRead()) {
            try {
                BufferedReader r = new BufferedReader(new InputStreamReader(new FileInputStream(f), "UTF-8")); String x, t = "";
                while ((x = r.readLine()) != null) {
                    x = x.trim(); if (x.length() < 3) continue;
                    if (x.startsWith("[")) t = x.substring(1, x.length() - 1).toUpperCase(Locale.US);
                    else if (x.lastIndexOf('.') > x.lastIndexOf('/') + 1 && new File(SD + x).isFile()) {
                        Juego j = new Juego(); j.tipo = t; j.ruta = SD + x; String n = x.substring(x.lastIndexOf('/') + 1); j.nombre = bonito(n.substring(0, n.lastIndexOf('.'))); juegos.add(j);
                    }
                }
                r.close();
            } catch (Exception e) { juegos.clear(); }
            ad.notifyDataSetChanged();
        }
        boolean no = juegos.isEmpty() || !f.exists();
        aviso.setText(txt("Insert the games card", "Pon la tarjeta de juegos")); aviso.setVisibility(no ? View.VISIBLE : View.GONE); grid.setVisibility(no ? View.GONE : View.VISIBLE);
        titulo.setVisibility(no ? View.GONE : View.VISIBLE);
        if (no) { juegos.clear(); ad.notifyDataSetChanged(); h.postDelayed(reintento, 2000); } else elegir();
    }
    /** Selects the last game played and shows its name before any button is pressed. */
    void elegir() {
        final int p = Math.min(getPreferences(0).getInt("pos", 0), juegos.size() - 1);
        titulo.setText(juegos.get(p).nombre);
        grid.post(new Runnable() { public void run() { if (juegos.isEmpty()) return; grid.requestFocusFromTouch(); grid.setSelection(p); } });
    }
    /** On-screen text follows the console language: Spanish, or English for any other. */
    static String txt(String en, String es) { return Locale.getDefault().getLanguage().equals("es") ? es : en; }
    static String bonito(String n) {
        if (n.equals("tmnt")) return txt("Ninja Turtles", "Tortugas Ninja"); if (n.equals("simpsons")) return txt("The Simpsons", "Los Simpson"); if (n.equals("tumblep")) return "Tumble Pop"; return n;
    }
    static String nucleo(String t) {
        if (t.equals("NES")) return "fceumm"; if (t.equals("SNES")) return "snes9x2005"; if (t.equals("GB") || t.equals("GBC")) return "tgbdual";
        if (t.equals("GBA")) return "mgba"; if (t.equals("MD")) return "picodrive"; if (t.equals("GG")) return "genesis_plus_gx_wide";
        if (t.equals("PS1")) return "pcsx_rearmed"; return "fbneo";
    }
    void abrir(int i) {
        if (i < 0 || i >= juegos.size()) return;
        if (!new File(juegos.get(i).ruta).exists()) { juegos.clear(); ad.notifyDataSetChanged(); cargar(); return; }
        long a = SystemClock.elapsedRealtime(); if (ultimo != 0 && a - ultimo < 3000) return; ultimo = a;
        Juego j = juegos.get(i); getPreferences(0).edit().putInt("pos", i).commit();
        String c = nucleo(j.tipo) + "_libretro_android.so";
        Intent n = new Intent(); n.setComponent(new ComponentName(EMU, EMU + ".MainActivity")); n.setData(Uri.parse(EMU + ".MainActivity"));
        n.putExtra("baseUsbPath", SD); n.putExtra("romPath", j.ruta); n.putExtra("coreName", c); n.putExtra("corePath", "/data/user/0/" + EMU + "/cores/" + c);
        n.putExtra("screenMode", 0); n.putExtra("scanLine", 1); n.putExtra("first_device_id", -1);
        cerrar.run(); Guardia.jugando(this, true);
        try { startActivity(n); } catch (RuntimeException e) { ultimo = 0; Guardia.jugando(this, false); Toast.makeText(this, "No se pudo abrir", 0).show(); }
    }
    public boolean dispatchKeyEvent(KeyEvent e) {
        int k = e.getKeyCode();
        if (k == KeyEvent.KEYCODE_VOLUME_UP || k == KeyEvent.KEYCODE_VOLUME_DOWN) return super.dispatchKeyEvent(e);
        if (k == KeyEvent.KEYCODE_BACK) k = 97; else if (k == KeyEvent.KEYCODE_DPAD_CENTER || k == KeyEvent.KEYCODE_ENTER) k = 96;
        boolean baja = e.getAction() == KeyEvent.ACTION_DOWN;
        if (k == KeyEvent.KEYCODE_BUTTON_L1) { l1 = baja; paso = 0; } if (k == KeyEvent.KEYCODE_BUTTON_R1) { r1 = baja; paso = 0; }
        if (baja && e.getRepeatCount() == 0) {
            paso = !(l1 && r1) ? 0 : k == CLAVE[paso] ? paso + 1 : 0;
            if (paso == CLAVE.length) { paso = 0; menuAdulto(); return true; }
            if (k == 96 && !juegos.isEmpty() && grid.getSelectedItemPosition() >= 0) { abrir(grid.getSelectedItemPosition()); return true; }
        }
        if (k >= 19 && k <= 22) return super.dispatchKeyEvent(e);
        return true; // el resto de los botones no hace nada
    }
    /** Vuelve a encender el filtro de botones si algo lo apago (permiso dado por adb). */
    void proteger() {
        try {
            ContentResolver r = getContentResolver(); String y = "peque.kid/peque.kid.Guardia", l = android.provider.Settings.Secure.getString(r, "enabled_accessibility_services");
            if (l == null || !l.contains(y)) android.provider.Settings.Secure.putString(r, "enabled_accessibility_services", l == null || l.length() == 0 || l.equals("null") ? y : l + ":" + y);
            if (android.provider.Settings.Secure.getInt(r, "accessibility_enabled", 0) != 1) android.provider.Settings.Secure.putInt(r, "accessibility_enabled", 1);
        } catch (RuntimeException e) { }
    }
    /** Si el filtro figura encendido pero no esta conectado, lo apaga y lo vuelve a encender. */
    final Runnable revisar = new Runnable() { public void run() {
        if (Guardia.viva) return;
        try { android.provider.Settings.Secure.putString(getContentResolver(), "enabled_accessibility_services", ""); } catch (RuntimeException e) { return; }
        h.postDelayed(new Runnable() { public void run() { proteger(); } }, 1000);
    } };
    void menuAdulto() {
        Guardia.adulto(this, true);
        Intent n = new Intent(Intent.ACTION_MAIN); n.setComponent(new ComponentName(MENU, EMU + ".activity.handpad.HandLanActivity")); n.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK); try { startActivity(n); } catch (RuntimeException e) { Guardia.adulto(this, false); }
    }
    final BaseAdapter ad = new BaseAdapter() {
        public int getCount() { return juegos.size(); } public Object getItem(int i) { return juegos.get(i); } public long getItemId(int i) { return i; }
        public View getView(int i, View v, ViewGroup g) {
            ImageView m = (ImageView) v;
            if (m == null) { m = new ImageView(Inicio.this); m.setLayoutParams(new AbsListView.LayoutParams(-1, 204)); m.setPadding(7, 7, 7, 7); m.setScaleType(ImageView.ScaleType.FIT_CENTER); }
            final String r = juegos.get(i).ruta, base = r.substring(0, r.lastIndexOf('.')); m.setTag(base);
            Bitmap b = cache.get(base); m.setImageBitmap(b); if (b == null) leer(base, m); return m;
        }
    };
    void leer(final String base, final ImageView m) {
        LECTOR.execute(new Runnable() { public void run() { if (!base.equals(m.getTag())) return; try {
            String[] q = base.split("/"); String caja = "/sdcard/ModoKid/" + q[q.length - 2] + "__" + q[q.length - 1] + ".jpg";
            String f = new File(caja).exists() ? caja : new File(base + ".png").exists() ? base + ".png" : base + ".jpg";
            BitmapFactory.Options o = new BitmapFactory.Options(); o.inJustDecodeBounds = true; BitmapFactory.decodeFile(f, o);
            o.inSampleSize = 1; while (o.outWidth / (o.inSampleSize * 2) >= 190 && o.outHeight / (o.inSampleSize * 2) >= 180) o.inSampleSize *= 2;
            o.inJustDecodeBounds = false; o.inPreferredConfig = Bitmap.Config.RGB_565; final Bitmap b = BitmapFactory.decodeFile(f, o);
            h.post(new Runnable() { public void run() { if (b != null) { cache.put(base, b); if (base.equals(m.getTag())) m.setImageBitmap(b); } } });
        } catch (Throwable t) { } } });
    }
}
