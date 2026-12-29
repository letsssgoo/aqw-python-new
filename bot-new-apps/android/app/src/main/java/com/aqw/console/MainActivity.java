package com.aqw.console;

import android.Manifest;
import android.app.Activity;
import android.app.ActivityManager;
import android.app.Notification;
import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.app.PendingIntent;
import android.content.Context;
import android.content.Intent;
import android.content.pm.PackageManager;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.os.PowerManager;
import android.provider.Settings;
import android.view.View;
import android.view.Window;
import android.webkit.WebChromeClient;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.TextView;

import com.chaquo.python.PyObject;
import com.chaquo.python.Python;
import com.chaquo.python.android.AndroidPlatform;

import java.io.File;
import java.io.FileOutputStream;
import java.io.InputStream;
import java.io.OutputStream;
import java.nio.charset.StandardCharsets;

public class MainActivity extends Activity {
    private static MainActivity instance;
    private WebView webView;
    private static final String CHANNEL_ID = "aqw_bot_running";

    public static MainActivity getInstance() {
        return instance;
    }

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        instance = this;
        Window window = getWindow();
        window.setStatusBarColor(0xFF0E141C);
        window.setNavigationBarColor(0xFF0E141C);
        createNotificationChannel();
        webView = new WebView(this);
        webView.setBackgroundColor(0xFF0E141C);
        WebSettings settings = webView.getSettings();
        settings.setJavaScriptEnabled(true);
        settings.setDomStorageEnabled(true);
        settings.setDatabaseEnabled(true);
        settings.setAllowFileAccess(true);
        settings.setMediaPlaybackRequiresUserGesture(false);
        settings.setTextZoom(100);
        webView.setWebViewClient(new WebViewClient());
        webView.setWebChromeClient(new WebChromeClient());
        setContentView(webView);
        startPython();
    }

    private void startPython() {
        new Thread(() -> {
            try {
                if (!Python.isStarted()) {
                    Python.start(new AndroidPlatform(getApplicationContext()));
                }
                File dataDir = new File(getFilesDir(), "data");
                if (!dataDir.exists()) {
                    dataDir.mkdirs();
                }
                File uiDir = new File(getFilesDir(), "ui");
                copyAssets("ui", uiDir);
                File scriptsDir = new File(dataDir, "scripts");
                if (!new File(scriptsDir, "bot").exists()) {
                    copyAssets("scripts", scriptsDir);
                }
                Python py = Python.getInstance();
                PyObject module = py.getModule("android_bridge");
                PyObject result = module.callAttr("launch", dataDir.getAbsolutePath(), uiDir.getAbsolutePath());
                final int port = result.toInt();
                runOnUiThread(() -> {
                    if (webView != null) {
                        webView.loadUrl("http://127.0.0.1:" + port + "/");
                    }
                });
            } catch (Throwable error) {
                final String message = error.toString();
                runOnUiThread(() -> showError(message));
            }
        }, "aqw-python-launcher").start();
    }

    private void showError(String message) {
        TextView view = new TextView(this);
        view.setBackgroundColor(0xFF0E141C);
        view.setTextColor(0xFFFFB4AB);
        view.setPadding(36, 72, 36, 36);
        view.setTextSize(14);
        view.setText("AQW Bot Console could not start the Python engine.\n\n" + message);
        setContentView(view);
    }

    private void copyAssets(String assetPath, File targetDir) throws Exception {
        String[] items = getAssets().list(assetPath);
        if (items == null || items.length == 0) {
            targetDir.getParentFile().mkdirs();
            try (InputStream input = getAssets().open(assetPath); OutputStream output = new FileOutputStream(targetDir)) {
                byte[] buffer = new byte[8192];
                int count;
                while ((count = input.read(buffer)) > 0) {
                    output.write(buffer, 0, count);
                }
            }
            return;
        }
        if (!targetDir.exists()) {
            targetDir.mkdirs();
        }
        for (String item : items) {
            String childAsset = assetPath + "/" + item;
            File childTarget = new File(targetDir, item);
            String[] childItems = getAssets().list(childAsset);
            if (childItems != null && childItems.length > 0) {
                copyAssets(childAsset, childTarget);
            } else {
                try (InputStream input = getAssets().open(childAsset); OutputStream output = new FileOutputStream(childTarget)) {
                    byte[] buffer = new byte[8192];
                    int count;
                    while ((count = input.read(buffer)) > 0) {
                        output.write(buffer, 0, count);
                    }
                }
            }
        }
    }

    private void createNotificationChannel() {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            NotificationChannel channel = new NotificationChannel(CHANNEL_ID, "AQW Bot Console", NotificationManager.IMPORTANCE_LOW);
            channel.setDescription("Bot running status and finish alerts");
            NotificationManager manager = getSystemService(NotificationManager.class);
            if (manager != null) {
                manager.createNotificationChannel(channel);
            }
        }
    }

    public boolean hasNotificationPermission() {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU) {
            return checkSelfPermission(Manifest.permission.POST_NOTIFICATIONS) == PackageManager.PERMISSION_GRANTED;
        }
        return true;
    }

    public boolean isIgnoringBatteryOptimizations() {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.M) {
            PowerManager manager = (PowerManager) getSystemService(Context.POWER_SERVICE);
            return manager != null && manager.isIgnoringBatteryOptimizations(getPackageName());
        }
        return true;
    }

    public boolean isBackgroundAllowed() {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.P) {
            ActivityManager manager = (ActivityManager) getSystemService(Context.ACTIVITY_SERVICE);
            return manager == null || !manager.isBackgroundRestricted();
        }
        return true;
    }

    public void requestNotificationPermission() {
        runOnUiThread(() -> {
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU && !hasNotificationPermission()) {
                requestPermissions(new String[]{Manifest.permission.POST_NOTIFICATIONS}, 1001);
            }
        });
    }

    public void openBatterySettings() {
        runOnUiThread(() -> {
            try {
                Intent intent = new Intent(Settings.ACTION_REQUEST_IGNORE_BATTERY_OPTIMIZATIONS);
                intent.setData(Uri.parse("package:" + getPackageName()));
                startActivity(intent);
            } catch (Exception error) {
                try {
                    startActivity(new Intent(Settings.ACTION_IGNORE_BATTERY_OPTIMIZATION_SETTINGS));
                } catch (Exception ignored) {
                }
            }
        });
    }

    public void openAppSettings() {
        runOnUiThread(() -> {
            try {
                Intent intent = new Intent(Settings.ACTION_APPLICATION_DETAILS_SETTINGS);
                intent.setData(Uri.parse("package:" + getPackageName()));
                startActivity(intent);
            } catch (Exception ignored) {
            }
        });
    }

    public void showNotification(String title, String text) {
        if (!hasNotificationPermission()) {
            return;
        }
        Intent intent = new Intent(this, MainActivity.class);
        intent.setFlags(Intent.FLAG_ACTIVITY_SINGLE_TOP | Intent.FLAG_ACTIVITY_CLEAR_TOP);
        int flags = PendingIntent.FLAG_UPDATE_CURRENT;
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.M) {
            flags |= PendingIntent.FLAG_IMMUTABLE;
        }
        PendingIntent pending = PendingIntent.getActivity(this, 0, intent, flags);
        Notification.Builder builder = Build.VERSION.SDK_INT >= Build.VERSION_CODES.O
                ? new Notification.Builder(this, CHANNEL_ID)
                : new Notification.Builder(this);
        builder.setContentTitle(title)
                .setContentText(text)
                .setSmallIcon(android.R.drawable.stat_sys_download_done)
                .setContentIntent(pending)
                .setAutoCancel(true);
        NotificationManager manager = (NotificationManager) getSystemService(Context.NOTIFICATION_SERVICE);
        if (manager != null) {
            manager.notify((int) (System.currentTimeMillis() % 100000), builder.build());
        }
    }

    @Override
    public void onBackPressed() {
        moveTaskToBack(true);
    }

    @Override
    protected void onDestroy() {
        if (instance == this) {
            instance = null;
        }
        super.onDestroy();
    }
}
