package com.theengineer.infinity;

import android.Manifest;
import android.annotation.SuppressLint;
import android.app.Activity;
import android.content.Intent;
import android.content.pm.PackageManager;
import android.graphics.Color;
import android.net.Uri;
import android.os.Bundle;
import android.speech.tts.TextToSpeech;
import java.util.Locale;
import android.view.KeyEvent;
import android.view.View;
import android.view.Window;
import android.webkit.CookieManager;
import android.webkit.PermissionRequest;
import android.webkit.WebChromeClient;
import android.webkit.WebResourceError;
import android.webkit.WebResourceRequest;
import android.webkit.WebSettings;
import android.webkit.JavascriptInterface;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.Button;
import android.widget.ImageView;
import android.widget.LinearLayout;
import android.widget.ProgressBar;
import android.view.animation.AlphaAnimation;
import android.view.animation.Animation;
import android.view.animation.DecelerateInterpolator;

/**
 * Infinity — a thin, full-screen shell around the live, auto-updating platform.
 * The page itself is served by Netlify from the same repository and refreshed by
 * GitHub Actions; this app only renders it, opens outside links in the phone browser,
 * shows a retry panel when there is no connection, and keeps a native dark splash
 * over the WebView until the first paint so the launch never looks like a browser.
 */
public class MainActivity extends Activity {

    /** الجسر الأصلي للنطق: WebView لا يشغّل speechSynthesis، فالنطق من نظام أندرويد نفسه. */
    public class AndroidTTSBridge {
        private final TextToSpeech tts;

        AndroidTTSBridge(TextToSpeech engine) {
            this.tts = engine;
        }

        @JavascriptInterface
        public boolean isAvailable() {
            return tts != null;
        }

        @JavascriptInterface
        public void speak(String text, String rate) {
            if (tts == null || text == null) {
                return;
            }
            float r = 1.0f;
            try {
                r = Float.parseFloat(rate);
            } catch (Exception ignored) {
                // نبقى على 1.0
            }
            if (r < 0.4f) r = 0.4f;
            if (r > 2.0f) r = 2.0f;
            tts.setSpeechRate(r);
            tts.stop();
            tts.speak(text, TextToSpeech.QUEUE_FLUSH, null, "infinity-v18");
        }

        @JavascriptInterface
        public void stop() {
            if (tts != null) {
                tts.stop();
            }
        }
    }

    private TextToSpeech tts;
    private volatile boolean ttsReady = false;

    private static final String HOME = "https://engraymanfm-oss.github.io/infinity-platform/";
    private static final String SITE_HOST = "engraymanfm-oss.github.io";
    /** لون الإقلاع الداكن: خلفية شاشة البداية وشريط الحالة. */
    private static final String SPLASH_COLOR = "#000F26";

    /** Links in the page use target="_blank"; dropping it lets shouldOverrideUrlLoading see the click. */
    private static final String EXTERNAL_JS =
            "(function(){var fix=function(){try{document.querySelectorAll('a[target=\"_blank\"]')"
            + ".forEach(function(a){a.removeAttribute('target');});}catch(e){}};fix();"
            + "try{var t=null;new MutationObserver(function(){clearTimeout(t);t=setTimeout(fix,400);})"
            + ".observe(document.documentElement,{childList:true,subtree:true});}catch(e){}})();";

    private static final int REQ_MIC = 7101;
    private PermissionRequest pendingAudio;

    private WebView web;
    private ProgressBar progress;
    private LinearLayout errorPanel;
    private View splash;
    private boolean firstPageShown = false;

    @SuppressLint("SetJavaScriptEnabled")
    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setContentView(R.layout.activity_main);

        Window window = getWindow();
        window.setStatusBarColor(Color.parseColor(SPLASH_COLOR));
        window.setNavigationBarColor(Color.parseColor(SPLASH_COLOR));

        web = findViewById(R.id.web);
        progress = findViewById(R.id.progress);
        errorPanel = findViewById(R.id.errorPanel);
        splash = findViewById(R.id.splash);
        Button retry = findViewById(R.id.retry);

        WebSettings s = web.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);
        s.setDatabaseEnabled(true);
        s.setUseWideViewPort(true);
        s.setLoadWithOverviewMode(true);
        s.setSupportZoom(false);
        s.setBuiltInZoomControls(false);
        s.setDisplayZoomControls(false);
        s.setMediaPlaybackRequiresUserGesture(false);
        s.setMixedContentMode(WebSettings.MIXED_CONTENT_NEVER_ALLOW);
        s.setCacheMode(WebSettings.LOAD_DEFAULT);
        s.setUserAgentString(s.getUserAgentString() + " InfinityApp/2.4");

        CookieManager.getInstance().setAcceptCookie(true);
        web.addJavascriptInterface(new AndroidTTSBridge(null), "AndroidTTS");
        initTts();
        web.setBackgroundColor(Color.parseColor("#050506"));
        web.setOverScrollMode(View.OVER_SCROLL_NEVER);

        web.setWebViewClient(new WebViewClient() {
            @Override
            public boolean shouldOverrideUrlLoading(WebView view, WebResourceRequest request) {
                return handleUrl(request.getUrl());
            }

            @Override
            public boolean shouldOverrideUrlLoading(WebView view, String url) {
                return handleUrl(Uri.parse(url));
            }

            @Override
            public void onPageFinished(WebView view, String url) {
                progress.setVisibility(View.GONE);
                errorPanel.setVisibility(View.GONE);
                hideSplash();
                view.evaluateJavascript(EXTERNAL_JS, null);
            }

            @Override
            public void onReceivedError(WebView view, WebResourceRequest request, WebResourceError error) {
                if (request.isForMainFrame()) {
                    hideSplash();
                    showError();
                }
            }
        });

        web.setWebChromeClient(new WebChromeClient() {
            @Override
            public void onProgressChanged(WebView view, int newProgress) {
                progress.setProgress(newProgress);
                progress.setVisibility(newProgress >= 100 ? View.GONE : View.VISIBLE);
            }

            /** المايك للمحادثة الصوتية: نطلب إذن النظام ثم نمنحه لصفحة ∞ */
            @Override
            public void onPermissionRequest(final PermissionRequest request) {
                runOnUiThread(() -> {
                    boolean wantsAudio = false;
                    for (String res : request.getResources()) {
                        if (PermissionRequest.RESOURCE_AUDIO_CAPTURE.equals(res)) {
                            wantsAudio = true;
                        }
                    }
                    if (!wantsAudio) {
                        request.deny();
                        return;
                    }
                    if (checkSelfPermission(Manifest.permission.RECORD_AUDIO) == PackageManager.PERMISSION_GRANTED) {
                        request.grant(new String[]{PermissionRequest.RESOURCE_AUDIO_CAPTURE});
                    } else {
                        pendingAudio = request;
                        requestPermissions(new String[]{Manifest.permission.RECORD_AUDIO}, REQ_MIC);
                    }
                });
            }
        });

        retry.setOnClickListener(v -> loadHome());
        loadHome();
    }

    /** نهيّئ محرك النطق العربي من النظام ثم نربط الجسر الحقيقي بدل الجسر الفارغ. */
    private void initTts() {
        tts = new TextToSpeech(this, status -> {
            if (status == TextToSpeech.SUCCESS && tts != null) {
                int ar = tts.setLanguage(new Locale("ar", "SA"));
                if (ar == TextToSpeech.LANG_MISSING_DATA || ar == TextToSpeech.LANG_NOT_SUPPORTED) {
                    tts.setLanguage(Locale.getDefault());
                }
                tts.setPitch(1.0f);
                ttsReady = true;
                runOnUiThread(() -> {
                    if (web != null) {
                        web.addJavascriptInterface(new AndroidTTSBridge(tts), "AndroidTTS");
                        web.evaluateJavascript("window.AndroidTTS && window.AndroidTTS.isAvailable()", null);
                    }
                });
            }
        });
    }

    private void loadHome() {
        errorPanel.setVisibility(View.GONE);
        progress.setVisibility(View.VISIBLE);
        web.loadUrl(HOME);
    }

    /** شاشة البداية الأصلية تختفي مرة واحدة فقط، بعد أول رسم للصفحة، بتلاشٍ ناعم. */
    private void hideSplash() {
        if (splash == null || splash.getVisibility() != View.VISIBLE || firstPageShown) {
            return;
        }
        firstPageShown = true;
        AlphaAnimation fade = new AlphaAnimation(1f, 0f);
        fade.setDuration(320);
        fade.setInterpolator(new DecelerateInterpolator());
        fade.setFillAfter(true);
        fade.setAnimationListener(new Animation.AnimationListener() {
            @Override
            public void onAnimationStart(Animation animation) {
            }

            @Override
            public void onAnimationEnd(Animation animation) {
                splash.setVisibility(View.GONE);
            }

            @Override
            public void onAnimationRepeat(Animation animation) {
            }
        });
        splash.startAnimation(fade);
    }

    private void showError() {
        progress.setVisibility(View.GONE);
        errorPanel.setVisibility(View.VISIBLE);
    }

    /** Same site stays inside the app; every other http(s) link opens in the phone browser. */
    private boolean handleUrl(Uri uri) {
        if (uri == null) {
            return true;
        }
        String scheme = uri.getScheme() == null ? "" : uri.getScheme().toLowerCase();
        String host = uri.getHost() == null ? "" : uri.getHost().toLowerCase();

        if (("http".equals(scheme) || "https".equals(scheme)) && SITE_HOST.equals(host)) {
            return false;
        }
        if ("http".equals(scheme) || "https".equals(scheme) || "mailto".equals(scheme)
                || "tel".equals(scheme) || "intent".equals(scheme)) {
            try {
                startActivity(new Intent(Intent.ACTION_VIEW, uri));
            } catch (Exception ignored) {
                // no app able to handle it: keep the user on the platform
            }
        }
        return true;
    }

    @Override
    public boolean onKeyDown(int keyCode, KeyEvent event) {
        if (keyCode == KeyEvent.KEYCODE_BACK && web != null && web.canGoBack()) {
            web.goBack();
            return true;
        }
        return super.onKeyDown(keyCode, event);
    }

    @Override
    public void onRequestPermissionsResult(int requestCode, String[] permissions, int[] grantResults) {
        if (requestCode == REQ_MIC && pendingAudio != null) {
            if (grantResults.length > 0 && grantResults[0] == PackageManager.PERMISSION_GRANTED) {
                pendingAudio.grant(new String[]{PermissionRequest.RESOURCE_AUDIO_CAPTURE});
            } else {
                pendingAudio.deny();
            }
            pendingAudio = null;
            return;
        }
        super.onRequestPermissionsResult(requestCode, permissions, grantResults);
    }

    @Override
    protected void onResume() {
        super.onResume();
        if (web != null) {
            web.onResume();
        }
    }

    @Override
    protected void onPause() {
        if (web != null) {
            web.onPause();
        }
        super.onPause();
    }

    @Override
    protected void onDestroy() {
        if (tts != null) {
            try {
                tts.stop();
                tts.shutdown();
            } catch (Exception ignored) {
                // لا شيء
            }
            tts = null;
        }
        if (web != null) {
            web.destroy();
        }
        super.onDestroy();
    }
}
