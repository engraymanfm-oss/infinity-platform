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

import org.json.JSONObject;

/**
 * Infinity — a thin, full-screen shell around the live, auto-updating platform.
 * The page itself is served by Netlify from the same repository and refreshed by
 * GitHub Actions; this app only renders it, opens outside links in the phone browser,
 * shows a retry panel when there is no connection, and keeps a native dark splash
 * over the WebView until the first paint so the launch never looks like a browser.
 *
 * v2.8: دخول قوقل يعمل داخل التطبيق بنفس آلية Infinity Family ولوحة القيادة:
 * صفحة الموافقة تُفتح في Chrome Custom Tab (بلا مكتبة خارجية)، وقوقل تعيد الرمز إلى
 * auth-callback.html التي تحوّله إلى infinityplatform://auth?id_token=… فيستقبله
 * onNewIntent/onCreate ويُمرَّر للصفحة عبر window.__onNativeGoogleToken(idToken).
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
    /** صفحة العودة من قوقل: تُفتح في نافذة آمنة لا داخل WebView. */
    private static final String AUTH_CALLBACK =
            "https://engraymanfm-oss.github.io/infinity-platform/auth-callback.html";
    private static final String AUTH_SCHEME = "infinityplatform";
    private static final String AUTH_HOST = "auth";
    /** علامة تُعرّف الصفحة بأنها داخل التطبيق (تُفعّل مسار النافذة الآمنة لدخول قوقل). */
    private static final String UA_SUFFIX = " InfinityApp/2.8";
    /** لون الإقلاع الداكن: خلفية شاشة البداية وشريط الحالة. */
    private static final String SPLASH_COLOR = "#000F26";

    /* مفاتيح Custom Tabs بلا مكتبة android.support.customtabs (الجلسة الفارغة كافية) */
    private static final String CT_SESSION = "android.support.customtabs.extra.SESSION";
    private static final String CT_TOOLBAR_COLOR = "android.support.customtabs.extra.TOOLBAR_COLOR";
    private static final String CT_SHOW_TITLE = "android.support.customtabs.extra.TITLE_VISIBILITY";
    private static final String CHROME_PACKAGE = "com.android.chrome";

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

    /** رمز قوقل الواصل من infinityplatform://auth قبل جهوزية الصفحة — يُسلَّم بعد تحميلها. */
    private String pendingGoogleToken = null;
    private boolean pageReady = false;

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
        s.setUserAgentString(s.getUserAgentString() + UA_SUFFIX);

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
                pageReady = true;
                view.evaluateJavascript(EXTERNAL_JS, null);
                deliverGoogleToken();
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
        /* فُتح التطبيق برابط عودة دخول قوقل (البارد): يُحفظ الرمز ويُسلَّم عند اكتمال الصفحة */
        captureAuthIntent(getIntent());
    }

    /* ---------------- دخول قوقل (عودة infinityplatform://auth) ---------------- */

    /** يسحب id_token من رابط infinityplatform://auth ويضعه في قائمة الانتظار. */
    private void captureAuthIntent(Intent intent) {
        if (intent == null || intent.getData() == null) {
            return;
        }
        Uri uri = intent.getData();
        String scheme = uri.getScheme() == null ? "" : uri.getScheme().toLowerCase();
        String host = uri.getHost() == null ? "" : uri.getHost().toLowerCase();
        if (!AUTH_SCHEME.equals(scheme) || !AUTH_HOST.equals(host)) {
            return;
        }
        String token = uri.getQueryParameter("id_token");
        if (token == null || token.isEmpty()) {
            token = uri.getQueryParameter("credential");
        }
        if (token == null || token.isEmpty()) {
            token = fromFragment(uri.getFragment());
        }
        if (token == null || token.isEmpty()) {
            return;
        }
        pendingGoogleToken = token;
        deliverGoogleToken();
    }

    /** الرمز قد يصل داخل الـfragment (auth#id_token=…) إن حوّله المتصفح هكذا. */
    private String fromFragment(String fragment) {
        if (fragment == null || fragment.isEmpty()) {
            return null;
        }
        String frag = fragment.startsWith("#") ? fragment.substring(1) : fragment;
        for (String kv : frag.split("&")) {
            int eq = kv.indexOf('=');
            if (eq <= 0) continue;
            String k = kv.substring(0, eq);
            if ("id_token".equals(k) || "credential".equals(k)) {
                return Uri.decode(kv.substring(eq + 1));
            }
        }
        return null;
    }

    /** يسلّم الرمز للصفحة مرة واحدة حين تكون جاهزة. */
    private void deliverGoogleToken() {
        if (pendingGoogleToken == null || web == null || !pageReady) {
            return;
        }
        final String token = pendingGoogleToken;
        pendingGoogleToken = null;
        final String js = "window.__onNativeGoogleToken&&window.__onNativeGoogleToken("
                + JSONObject.quote(token) + ");";
        runOnUiThread(() -> {
            try {
                web.evaluateJavascript(js, null);
            } catch (Exception e) {
                pendingGoogleToken = token;
            }
        });
    }

    @Override
    protected void onNewIntent(Intent intent) {
        super.onNewIntent(intent);
        setIntent(intent);
        /* التطبيق كان مفتوحًا وعاد من نافذة قوقل: يصل الرمز هنا */
        captureAuthIntent(intent);
        if (web != null && pageReady) {
            deliverGoogleToken();
        }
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

    /**
     * الموقع نفسه يبقى داخل التطبيق. روابط دخول قوقل (الموافقة وصفحة العودة) تُفتح في
     * Chrome Custom Tab لأن قوقل ترفض تسجيل الدخول داخل WebView. وكل رابط آخر يُفتح في تطبيقه.
     */
    private boolean handleUrl(Uri uri) {
        if (uri == null) {
            return true;
        }
        String scheme = uri.getScheme() == null ? "" : uri.getScheme().toLowerCase();
        String host = uri.getHost() == null ? "" : uri.getHost().toLowerCase();

        /* intent:// يُفكّ إلى Intent حقيقي — بدلًا من تمريره كرابط نصي لا يفتح شيئًا */
        if ("intent".equals(scheme)) {
            return openIntentUri(uri);
        }
        /* رابط التطبيق نفسه (لو وصل داخل WebView) يُعالَج في مكانه بلا إعادة فتح التطبيق */
        if (AUTH_SCHEME.equals(scheme)) {
            captureAuthIntent(new Intent(Intent.ACTION_VIEW, uri));
            return true;
        }
        /* رابط العودة من قوقل: لا يُحبس داخل WebView */
        if (("http".equals(scheme) || "https".equals(scheme))
                && uri.toString().startsWith(AUTH_CALLBACK)) {
            if (openCustomTab(uri)) {
                return true;
            }
            return false;
        }
        if (("http".equals(scheme) || "https".equals(scheme)) && SITE_HOST.equals(host)) {
            return false;
        }
        if ("http".equals(scheme) || "https".equals(scheme)) {
            /* صفحة موافقة قوقل: نافذة آمنة (Custom Tab) وإلا رفضت قوقل تسجيل الدخول */
            if (isGoogleAuthHost(host)) {
                if (openCustomTab(uri)) {
                    return true;
                }
                return false;
            }
            openExternally(uri);
            return true;
        }
        if ("mailto".equals(scheme) || "tel".equals(scheme) || "sms".equals(scheme)
                || "smsto".equals(scheme) || "mms".equals(scheme)) {
            openExternally(uri);
            return true;
        }
        openExternally(uri);
        return true;
    }

    /** hosts قوقل التي يجب ألا تعمل داخل WebView: الموافقة والدخول. */
    private boolean isGoogleAuthHost(String host) {
        return host.equals("accounts.google.com")
                || host.equals("accounts.youtube.com")
                || host.endsWith(".accounts.google.com");
    }

    /** intent:// → Intent.parseUri (بدل تمريره كرابط نصي لا يفتح شيئًا). */
    private boolean openIntentUri(Uri uri) {
        Intent parsed = null;
        try {
            parsed = Intent.parseUri(uri.toString(), Intent.URI_INTENT_SCHEME);
        } catch (Exception e) {
            parsed = null;
        }
        if (parsed != null) {
            /* إن كان وجهةً ويب لموقعنا أو قوقل، فالأفضل نافذة آمنة لا متصفح كامل */
            Uri data = parsed.getData();
            String dataScheme = data == null || data.getScheme() == null ? "" : data.getScheme().toLowerCase();
            String dataHost = data == null || data.getHost() == null ? "" : data.getHost().toLowerCase();
            if (("http".equals(dataScheme) || "https".equals(dataScheme))
                    && (isGoogleAuthHost(dataHost) || SITE_HOST.equals(dataHost))) {
                if (openCustomTab(data)) {
                    return true;
                }
            }
            try {
                startActivity(parsed);
                return true;
            } catch (Exception e) {
                /* التطبيق المطلوب غير مثبّت: نستعمل عنوان الاحتياط إن وُجد */
                String fb = parsed.getStringExtra("browser_fallback_url");
                if (fb != null && !fb.isEmpty()) {
                    String h = Uri.parse(fb).getHost();
                    if (h != null && isGoogleAuthHost(h.toLowerCase())) {
                        if (openCustomTab(Uri.parse(fb))) {
                            return true;
                        }
                    }
                    openExternally(Uri.parse(fb));
                    return true;
                }
            }
        }
        /* فكّ الرابط يدويًا كملاذ أخير: https://host/path من intent://host/path */
        String raw = uri.toString();
        int at = raw.indexOf("://");
        if (at > 0) {
            String rest = raw.substring(at + 3);
            int hash = rest.indexOf('#');
            if (hash > 0) rest = rest.substring(0, hash);
            Uri https = Uri.parse("https://" + rest);
            String h = https.getHost();
            if (h != null && isGoogleAuthHost(h.toLowerCase()) && openCustomTab(https)) {
                return true;
            }
            openExternally(https);
        }
        return true;
    }

    /** فتح رابط في Chrome Custom Tab بلا مكتبة خارجية، والرجوع لأي متصفح عند تعذّر Chrome. */
    private boolean openCustomTab(Uri uri) {
        try {
            Intent tab = new Intent(Intent.ACTION_VIEW, uri);
            Bundle extras = new Bundle();
            extras.putBinder(CT_SESSION, null);
            tab.putExtras(extras);
            tab.putExtra(CT_TOOLBAR_COLOR, Color.parseColor(SPLASH_COLOR));
            tab.putExtra(CT_SHOW_TITLE, 1);
            if (isPackageInstalled(CHROME_PACKAGE)) {
                tab.setPackage(CHROME_PACKAGE);
            }
            tab.addCategory(Intent.CATEGORY_BROWSABLE);
            startActivity(tab);
            return true;
        } catch (Exception ignored) {
            // نسخة ثانية: أي متصفح مثبّت
        }
        try {
            Intent any = new Intent(Intent.ACTION_VIEW, uri);
            any.putExtra(CT_TOOLBAR_COLOR, Color.parseColor(SPLASH_COLOR));
            any.addCategory(Intent.CATEGORY_BROWSABLE);
            startActivity(any);
            return true;
        } catch (Exception ignored) {
            return false;
        }
    }

    private boolean isPackageInstalled(String pkg) {
        try {
            getPackageManager().getApplicationInfo(pkg, 0);
            return true;
        } catch (Exception e) {
            return false;
        }
    }

    private void openExternally(Uri uri) {
        try {
            startActivity(new Intent(Intent.ACTION_VIEW, uri));
        } catch (Exception ignored) {
            // لا تطبيق يستطيع فتحه: نُبقي المستخدم في المنصة
        }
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
