package es.esquivias.juego;

import android.app.Activity;
import android.content.Intent;
import android.graphics.Color;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.view.View;
import android.view.WindowInsets;
import android.view.WindowInsetsController;
import android.view.WindowManager;
import android.webkit.RenderProcessGoneDetail;
import android.webkit.WebResourceRequest;
import android.webkit.WebResourceResponse;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import java.io.ByteArrayInputStream;
import java.io.IOException;
import java.util.HashMap;
import java.util.Map;

/** Pantalla única: el juego en un WebView a pantalla completa. Todo se lee de assets, sin internet. */
public class MainActivity extends Activity {
  // origen propio con https para que fetch y la partida guardada (localStorage) funcionen
  private static final String HOST = "esquivias.invalid", INICIO = "https://" + HOST + "/index.html";
  private WebView web;
  private long atras;

  @Override protected void onCreate(Bundle b) {
    super.onCreate(b);
    getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
    crear();
  }

  private void crear() {
    web = new WebView(this);
    web.setBackgroundColor(Color.rgb(31, 26, 23));
    web.setOverScrollMode(View.OVER_SCROLL_NEVER);
    web.setVerticalScrollBarEnabled(false);
    web.setHorizontalScrollBarEnabled(false);
    WebSettings s = web.getSettings();
    s.setJavaScriptEnabled(true);
    s.setDomStorageEnabled(true);
    s.setMediaPlaybackRequiresUserGesture(false);
    s.setAllowFileAccess(false);
    s.setAllowContentAccess(false);
    s.setSupportZoom(false);
    s.setTextZoom(100);
    s.setUserAgentString(s.getUserAgentString() + " EsquiviasApp/1");
    web.setRendererPriorityPolicy(WebView.RENDERER_PRIORITY_IMPORTANT, true);
    web.setWebViewClient(new Cliente(this));
    setContentView(web);
    inmersivo();
    web.loadUrl(INICIO);
  }

  private void inmersivo() {
    if (Build.VERSION.SDK_INT >= 30) {
      getWindow().setDecorFitsSystemWindows(false);
      WindowInsetsController c = getWindow().getInsetsController();
      if (c != null) {
        c.setSystemBarsBehavior(WindowInsetsController.BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE);
        c.hide(WindowInsets.Type.systemBars());
      }
    } else {
      getWindow().getDecorView().setSystemUiVisibility(View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY | View.SYSTEM_UI_FLAG_FULLSCREEN
          | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION | View.SYSTEM_UI_FLAG_LAYOUT_STABLE
          | View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN | View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION);
    }
  }

  @Override public void onWindowFocusChanged(boolean f) { super.onWindowFocusChanged(f); if (f) inmersivo(); }
  @Override protected void onPause() { web.onPause(); super.onPause(); }
  @Override protected void onResume() { super.onResume(); web.onResume(); inmersivo(); }
  @Override protected void onDestroy() { web.destroy(); super.onDestroy(); }

  // atrás: dos veces seguidas para salir, así un gesto sin querer no corta la partida
  @Override public void onBackPressed() {
    long t = System.currentTimeMillis();
    if (t - atras < 2000) { finish(); return; }
    atras = t;
    android.widget.Toast.makeText(this, "Pulsa atrás otra vez para salir", android.widget.Toast.LENGTH_SHORT).show();
  }

  // estática a propósito: d8 falla con las clases internas que genera JDK 21
  private static final class Cliente extends WebViewClient {
    final MainActivity a;
    Cliente(MainActivity a) { this.a = a; }

    @Override public boolean shouldOverrideUrlLoading(WebView v, WebResourceRequest r) {
      Uri u = r.getUrl();
      if (HOST.equals(u.getHost())) return false;
      if ("https".equals(u.getScheme())) try { a.startActivity(new Intent(Intent.ACTION_VIEW, u)); } catch (Exception e) { /* sin navegador */ }
      return true;
    }

    @Override public WebResourceResponse shouldInterceptRequest(WebView v, WebResourceRequest r) {
      Uri u = r.getUrl();
      String p = u.getPath();
      if (!HOST.equals(u.getHost()) || p == null || p.contains("..")) return nada();
      String f = p.length() < 2 ? "index.html" : p.substring(1);
      try {
        Map<String, String> h = new HashMap<>();
        h.put("Cache-Control", "no-store");
        String t = tipo(f);
        return new WebResourceResponse(t, t.startsWith("font") || t.startsWith("image") ? null : "utf-8", 200, "OK", h, a.getAssets().open("juego/" + f));
      } catch (IOException e) { return nada(); }
    }

    private WebResourceResponse nada() {
      return new WebResourceResponse("text/plain", "utf-8", 404, "No", new HashMap<String, String>(), new ByteArrayInputStream(new byte[0]));
    }

    private String tipo(String f) {
      if (f.endsWith(".html")) return "text/html";
      if (f.endsWith(".js")) return "text/javascript";
      if (f.endsWith(".css")) return "text/css";
      if (f.endsWith(".json")) return "application/json";
      if (f.endsWith(".woff2")) return "font/woff2";
      if (f.endsWith(".png")) return "image/png";
      return "application/octet-stream";
    }

    // si Android mata el proceso gráfico por memoria, se vuelve a cargar en vez de cerrarse
    @Override public boolean onRenderProcessGone(WebView v, RenderProcessGoneDetail d) {
      if (v == a.web) { a.web.destroy(); a.crear(); }
      return true;
    }
  }
}
