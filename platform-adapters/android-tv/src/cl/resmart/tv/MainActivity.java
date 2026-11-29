package cl.resmart.tv;

import android.app.Activity;
import android.os.Bundle;
import android.view.KeyEvent;
import android.view.View;
import android.view.Window;
import android.view.WindowManager;
import android.webkit.JavascriptInterface;
import android.webkit.WebChromeClient;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;

/**
 * ReSmart TV para Android TV / Google TV / Fire TV: muestra la app web comun (assets/app) en un WebView.
 * El video lo reproduce el WebView del sistema (decodificador del propio TV).
 * Estado: compilado en laboratorio, NO probado en ningun dispositivo Android.
 */
public class MainActivity extends Activity {
    private WebView web;

    @Override
    protected void onCreate(Bundle state) {
        super.onCreate(state);
        requestWindowFeature(Window.FEATURE_NO_TITLE);
        getWindow().setFlags(WindowManager.LayoutParams.FLAG_FULLSCREEN, WindowManager.LayoutParams.FLAG_FULLSCREEN);
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        web = new WebView(this);
        WebSettings s = web.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);
        s.setMediaPlaybackRequiresUserGesture(false);
        // La pagina es local (assets) y necesita leer channels.json y descargar listas M3U de otros dominios.
        // Solo se cargan archivos propios del paquete; no se navega a paginas externas (ver WebViewClient).
        s.setAllowFileAccess(true);
        s.setAllowFileAccessFromFileURLs(true);
        s.setAllowUniversalAccessFromFileURLs(true);
        web.setWebChromeClient(new WebChromeClient());
        web.setWebViewClient(new WebViewClient() {
            @Override
            public boolean shouldOverrideUrlLoading(WebView v, String url) {
                return !url.startsWith("file:///android_asset/");   // bloquea navegacion fuera de la app
            }
        });
        web.addJavascriptInterface(new Bridge(), "ReSmartAndroid");
        web.setFocusable(true);
        web.setFocusableInTouchMode(true);
        setContentView(web);
        web.requestFocus(View.FOCUS_DOWN);
        web.loadUrl("file:///android_asset/app/index.html");
    }

    private void sendKey(int jsKeyCode) {
        web.evaluateJavascript("(function(){var e=new KeyboardEvent('keydown',{bubbles:true});"
                + "Object.defineProperty(e,'keyCode',{get:function(){return " + jsKeyCode + ";}});"
                + "document.dispatchEvent(e);})()", null);
    }

    @Override
    public boolean dispatchKeyEvent(KeyEvent ev) {
        if (ev.getAction() == KeyEvent.ACTION_DOWN) {
            switch (ev.getKeyCode()) {
                case KeyEvent.KEYCODE_BACK: sendKey(27); return true;          // Volver
                case KeyEvent.KEYCODE_CHANNEL_UP: sendKey(427); return true;
                case KeyEvent.KEYCODE_CHANNEL_DOWN: sendKey(428); return true;
                case KeyEvent.KEYCODE_PROG_RED: sendKey(403); return true;
                default: break;
            }
        } else if (ev.getKeyCode() == KeyEvent.KEYCODE_BACK) {
            return true;
        }
        return super.dispatchKeyEvent(ev);
    }

    @Override
    protected void onPause() { super.onPause(); web.onPause(); }

    @Override
    protected void onResume() { super.onResume(); web.onResume(); }

    @Override
    protected void onDestroy() { web.destroy(); super.onDestroy(); }

    private class Bridge {
        @JavascriptInterface
        public void exit() { runOnUiThread(new Runnable() { public void run() { finish(); } }); }
    }
}
