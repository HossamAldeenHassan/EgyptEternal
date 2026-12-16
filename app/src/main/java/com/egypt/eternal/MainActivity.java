package com.egypt.eternal;

import android.app.Activity;
import android.content.Intent;
import android.graphics.Color;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.view.View;
import android.view.ViewGroup;
import android.webkit.WebChromeClient;
import android.webkit.WebResourceRequest;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;

/**
 * شاشة التطبيق الوحيدة: WebView بيحمّل ملف الويب المحلي assets/index.html.
 * مفيش صلاحية إنترنت في المانيفست، فكل حاجة أوفلاين.
 *
 * زر الرجوع: بنسأل الصفحة الأول (window.appBack). لو الصفحة قالت إنها
 * اتعاملت معاه (قفلت العالم ثلاثي الأبعاد أو المودال أو رجعت للرئيسية)
 * بنسيبها، ولو لأ بنقفل التطبيق.
 */
public class MainActivity extends Activity {

    private WebView web;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        setTheme(R.style.AppTheme);
        super.onCreate(savedInstanceState);

        web = new WebView(this);
        web.setLayoutParams(new ViewGroup.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.MATCH_PARENT));
        web.setBackgroundColor(Color.parseColor("#1d1608"));
        web.setOverScrollMode(View.OVER_SCROLL_NEVER);
        // WebGL needs a hardware layer; without it some devices fall back to
        // software rendering and Three.js fails to create a context.
        web.setLayerType(View.LAYER_TYPE_HARDWARE, null);

        WebSettings s = web.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);
        s.setDatabaseEnabled(true);
        s.setAllowFileAccess(true);
        s.setAllowContentAccess(true);
        s.setMediaPlaybackRequiresUserGesture(false);
        s.setSupportZoom(false);
        s.setBuiltInZoomControls(false);
        s.setDisplayZoomControls(false);
        s.setCacheMode(WebSettings.LOAD_DEFAULT);
        s.setLoadWithOverviewMode(true);
        s.setUseWideViewPort(true);
        // The 3D world loads via iframe srcdoc from file://; allow file-origin
        // access so its scripts/canvas run (app is offline, no INTERNET perm).
        s.setAllowFileAccessFromFileURLs(true);
        s.setAllowUniversalAccessFromFileURLs(true);
        s.setMixedContentMode(WebSettings.MIXED_CONTENT_NEVER_ALLOW);

        web.setWebViewClient(new WebViewClient() {
            @Override
            public boolean shouldOverrideUrlLoading(WebView view, WebResourceRequest request) {
                return handleUrl(request != null ? request.getUrl() : null);
            }

            @Override
            @SuppressWarnings("deprecation")
            public boolean shouldOverrideUrlLoading(WebView view, String url) {
                return handleUrl(url != null ? Uri.parse(url) : null);
            }

            private boolean handleUrl(Uri uri) {
                if (uri == null) return true;
                String s = uri.toString();
                if (s.startsWith("file:///android_asset/")) return false;
                String scheme = uri.getScheme();
                if ("https".equalsIgnoreCase(scheme) || "geo".equalsIgnoreCase(scheme)) {
                    try {
                        startActivity(new Intent(Intent.ACTION_VIEW, uri));
                    } catch (Exception ignored) { }
                    return true;
                }
                return true;
            }
        });
        web.setWebChromeClient(new WebChromeClient());

        setContentView(web);
        web.loadUrl("file:///android_asset/index.html");

        // أندرويد 13+ بيستخدم OnBackInvokedCallback بدل onBackPressed.
        if (Build.VERSION.SDK_INT >= 33) {
            registerBackCallback();
        }
    }

    private void registerBackCallback() {
        getOnBackInvokedDispatcher().registerOnBackInvokedCallback(
                android.window.OnBackInvokedDispatcher.PRIORITY_DEFAULT,
                new android.window.OnBackInvokedCallback() {
                    @Override
                    public void onBackInvoked() {
                        handleBack();
                    }
                });
    }

    /** بيسأل الصفحة لو عايزة تمسك زر الرجوع، وإلا يقفل التطبيق. */
    private void handleBack() {
        if (web == null) {
            finish();
            return;
        }
        web.evaluateJavascript(
                "(function(){try{return !!(window.appBack&&window.appBack())}catch(e){return false}})()",
                value -> {
                    if (!"true".equals(value)) {
                        finish();
                    }
                });
    }

    @Override
    @SuppressWarnings("deprecation")
    public void onBackPressed() {
        // على أندرويد 13+ الـcallback هو اللي بيتنادى، والسطر ده احتياطي.
        if (Build.VERSION.SDK_INT >= 33) {
            super.onBackPressed();
            return;
        }
        handleBack();
    }

    @Override
    protected void onPause() {
        super.onPause();
        if (web != null) {
            web.onPause();
        }
    }

    @Override
    protected void onResume() {
        super.onResume();
        if (web != null) {
            web.onResume();
        }
    }

    @Override
    protected void onDestroy() {
        if (web != null) {
            web.loadUrl("about:blank");
            web.destroy();
            web = null;
        }
        super.onDestroy();
    }
}
