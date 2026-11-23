import os

base_dir = r'C:\Users\Admin\Desktop\PiranCenter\android'
app_dir = os.path.join(base_dir, 'app')
main_java = os.path.join(app_dir, 'src', 'main', 'java', 'com', 'pirancenter', 'app')
main_res = os.path.join(app_dir, 'src', 'main', 'res')
values_dir = os.path.join(main_res, 'values')
layout_dir = os.path.join(main_res, 'layout')
wrapper_dir = os.path.join(base_dir, 'gradle', 'wrapper')
workflows_dir = r'C:\Users\Admin\Desktop\PiranCenter\.github\workflows'

for d in [base_dir, app_dir, main_java, values_dir, layout_dir, wrapper_dir, workflows_dir]:
    os.makedirs(d, exist_ok=True)

# 1. settings.gradle
with open(os.path.join(base_dir, 'settings.gradle'), 'w', encoding='utf-8') as f:
    f.write("""pluginManagement {
    repositories {
        google()
        mavenCentral()
        gradlePluginPortal()
    }
}
dependencyResolutionManagement {
    repositoriesMode.set(RepositoriesMode.FAIL_ON_PROJECT_REPOS)
    repositories {
        google()
        mavenCentral()
    }
}
rootProject.name = "PiranCenter"
include ':app'
""")

# 2. build.gradle (Project)
with open(os.path.join(base_dir, 'build.gradle'), 'w', encoding='utf-8') as f:
    f.write("""buildscript {
    repositories {
        google()
        mavenCentral()
    }
    dependencies {
        classpath 'com.android.tools.build:gradle:8.2.2'
    }
}

task clean(type: Delete) {
    delete rootProject.buildDir
}
""")

# 3. gradle.properties
with open(os.path.join(base_dir, 'gradle.properties'), 'w', encoding='utf-8') as f:
    f.write("""org.gradle.jvmargs=-Xmx2048m -Dfile.encoding=UTF-8
android.useAndroidX=true
android.enableJetifier=true
""")

# 4. gradle-wrapper.properties
with open(os.path.join(wrapper_dir, 'gradle-wrapper.properties'), 'w', encoding='utf-8') as f:
    f.write("""distributionBase=GRADLE_USER_HOME
distributionPath=wrapper/dists
distributionUrl=https\\://services.gradle.org/distributions/gradle-8.2-bin.zip
zipStoreBase=GRADLE_USER_HOME
zipStorePath=wrapper/dists
""")

# 5. app/build.gradle
with open(os.path.join(app_dir, 'build.gradle'), 'w', encoding='utf-8') as f:
    f.write("""plugins {
    id 'com.android.application'
}

android {
    namespace 'com.pirancenter.app'
    compileSdk 34

    defaultConfig {
        applicationId "com.pirancenter.app"
        minSdk 21
        targetSdk 34
        versionCode 1
        versionName "1.0.0"

        testInstrumentationRunner "androidx.test.runner.AndroidJUnitRunner"
    }

    buildTypes {
        release {
            minifyEnabled false
            proguardFiles getDefaultProguardFile('proguard-android-optimize.txt'), 'proguard-rules.pro'
        }
    }
    compileOptions {
        sourceCompatibility JavaVersion.VERSION_1_8
        targetCompatibility JavaVersion.VERSION_1_8
    }
}

dependencies {
    implementation 'androidx.appcompat:appcompat:1.6.1'
    implementation 'com.google.android.material:material:1.11.0'
    implementation 'androidx.swiperefreshlayout:swiperefreshlayout:1.1.0'
    implementation 'androidx.webkit:webkit:1.10.0'
}
""")

# 6. AndroidManifest.xml
with open(os.path.join(app_dir, 'src', 'main', 'AndroidManifest.xml'), 'w', encoding='utf-8') as f:
    f.write("""<?xml version="1.0" encoding="utf-8"?>
<manifest xmlns:android="http://schemas.android.com/apk/res/android">

    <uses-permission android:name="android.permission.INTERNET" />
    <uses-permission android:name="android.permission.ACCESS_NETWORK_STATE" />
    <uses-permission android:name="android.permission.CAMERA" />
    <uses-permission android:name="android.permission.READ_EXTERNAL_STORAGE" android:maxSdkVersion="32" />
    <uses-permission android:name="android.permission.READ_MEDIA_IMAGES" />

    <application
        android:allowBackup="true"
        android:icon="@mipmap/ic_launcher"
        android:label="@string/app_name"
        android:roundIcon="@mipmap/ic_launcher_round"
        android:supportsRtl="true"
        android:theme="@style/Theme.PiranCenter"
        android:usesCleartextTraffic="true">
        <activity
            android:name=".MainActivity"
            android:exported="true"
            android:configChanges="orientation|screenSize|keyboardHidden"
            android:windowSoftInputMode="adjustResize">
            <intent-filter>
                <action android:name="android.intent.action.MAIN" />
                <category android:name="android.intent.category.LAUNCHER" />
            </intent-filter>
        </activity>
    </application>

</manifest>
""")

# 7. strings.xml, colors.xml, styles.xml
with open(os.path.join(values_dir, 'strings.xml'), 'w', encoding='utf-8') as f:
    f.write("""<resources>
    <string name="app_name">پیران‌سنتر</string>
</resources>
""")

with open(os.path.join(values_dir, 'colors.xml'), 'w', encoding='utf-8') as f:
    f.write("""<resources>
    <color name="brand_red">#A62626</color>
    <color name="brand_red_dark">#8E1F1F</color>
    <color name="bg_dark">#0F172A</color>
    <color name="white">#FFFFFF</color>
</resources>
""")

with open(os.path.join(values_dir, 'styles.xml'), 'w', encoding='utf-8') as f:
    f.write("""<resources>
    <style name="Theme.PiranCenter" parent="Theme.MaterialComponents.Light.NoActionBar">
        <item name="colorPrimary">@color/brand_red</item>
        <item name="colorPrimaryDark">@color/brand_red_dark</item>
        <item name="colorAccent">@color/brand_red</item>
        <item name="android:statusBarColor">@color/brand_red</item>
    </style>
</resources>
""")

# 8. activity_main.xml
with open(os.path.join(layout_dir, 'activity_main.xml'), 'w', encoding='utf-8') as f:
    f.write("""<?xml version="1.0" encoding="utf-8"?>
<androidx.swiperefreshlayout.widget.SwipeRefreshLayout 
    xmlns:android="http://schemas.android.com/apk/res/android"
    android:id="@+id/swipeRefresh"
    android:layout_width="match_parent"
    android:layout_height="match_parent">

    <WebView
        android:id="@+id/webView"
        android:layout_width="match_parent"
        android:layout_height="match_parent" />

</androidx.swiperefreshlayout.widget.SwipeRefreshLayout>
""")

# 9. MainActivity.java
with open(os.path.join(main_java, 'MainActivity.java'), 'w', encoding='utf-8') as f:
    f.write("""package com.pirancenter.app;

import android.annotation.SuppressLint;
import android.content.Intent;
import android.graphics.Bitmap;
import android.net.Uri;
import android.os.Bundle;
import android.webkit.ValueCallback;
import android.webkit.WebChromeClient;
import android.webkit.WebResourceRequest;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import androidx.activity.OnBackPressedCallback;
import androidx.annotation.Nullable;
import androidx.appcompat.app.AppCompatActivity;
import androidx.swiperefreshlayout.widget.SwipeRefreshLayout;

public class MainActivity extends AppCompatActivity {

    private static final String APP_URL = "https://pirancenter.shahramsade87.workers.dev";
    private static final int FILE_CHOOSER_RESULT_CODE = 1001;

    private WebView webView;
    private SwipeRefreshLayout swipeRefresh;
    private ValueCallback<Uri[]> uploadMessage;

    @Override
    @SuppressLint("SetJavaScriptEnabled")
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setContentView(R.layout.activity_main);

        webView = findViewById(R.id.webView);
        swipeRefresh = findViewById(R.id.swipeRefresh);

        // Pull to refresh
        swipeRefresh.setColorSchemeResources(R.color.brand_red);
        swipeRefresh.setOnRefreshListener(() -> webView.reload());

        // Configure WebSettings
        WebSettings settings = webView.getSettings();
        settings.setJavaScriptEnabled(true);
        settings.setDomStorageEnabled(true);
        settings.setDatabaseEnabled(true);
        settings.setCacheMode(WebSettings.LOAD_DEFAULT);
        settings.setUseWideViewPort(true);
        settings.setLoadWithOverviewMode(true);
        settings.setSupportZoom(false);
        settings.setBuiltInZoomControls(false);
        settings.setAllowFileAccess(true);
        settings.setAllowContentAccess(true);
        settings.setMediaPlaybackRequiresUserGesture(false);

        // Custom WebViewClient for handling external intents (tel, whatsapp, telegram)
        webView.setWebViewClient(new WebViewClient() {
            @Override
            public boolean shouldOverrideUrlLoading(WebView view, WebResourceRequest request) {
                String url = request.getUrl().toString();
                if (url.startsWith("tel:") || url.startsWith("whatsapp:") || url.startsWith("tg:") ||
                    url.startsWith("https://wa.me/") || url.startsWith("https://t.me/")) {
                    try {
                        Intent intent = new Intent(Intent.ACTION_VIEW, Uri.parse(url));
                        startActivity(intent);
                        return true;
                    } catch (Exception e) {
                        return false;
                    }
                }
                return false;
            }

            @Override
            public void onPageStarted(WebView view, String url, Bitmap favicon) {
                super.onPageStarted(view, url, favicon);
            }

            @Override
            public void onPageFinished(WebView view, String url) {
                super.onPageFinished(view, url);
                swipeRefresh.setRefreshing(false);
            }
        });

        // WebChromeClient for File Uploads (camera / gallery)
        webView.setWebChromeClient(new WebChromeClient() {
            @Override
            public boolean onShowFileChooser(WebView webView, ValueCallback<Uri[]> filePathCallback,
                                            FileChooserParams fileChooserParams) {
                if (uploadMessage != null) {
                    uploadMessage.onReceiveValue(null);
                    uploadMessage = null;
                }
                uploadMessage = filePathCallback;

                Intent intent = fileChooserParams.createIntent();
                try {
                    startActivityForResult(intent, FILE_CHOOSER_RESULT_CODE);
                } catch (Exception e) {
                    uploadMessage = null;
                    return false;
                }
                return true;
            }
        });

        // Handle Android Back Navigation
        getOnBackPressedDispatcher().addCallback(this, new OnBackPressedCallback(true) {
            @Override
            public void handleOnBackPressed() {
                if (webView.canGoBack()) {
                    webView.goBack();
                } else {
                    finish();
                }
            }
        });

        // Load the live app
        webView.loadUrl(APP_URL);
    }

    @Override
    protected void onActivityResult(int requestCode, int resultCode, @Nullable Intent data) {
        super.onActivityResult(requestCode, resultCode, data);
        if (requestCode == FILE_CHOOSER_RESULT_CODE) {
            if (uploadMessage != null) {
                Uri[] results = null;
                if (resultCode == RESULT_OK && data != null) {
                    String dataString = data.getDataString();
                    if (dataString != null) {
                        results = new Uri[]{Uri.parse(dataString)};
                    } else if (data.getClipData() != null) {
                        int numSelectedFiles = data.getClipData().getItemCount();
                        results = new Uri[numSelectedFiles];
                        for (int i = 0; i < numSelectedFiles; i++) {
                            results[i] = data.getClipData().getItemAt(i).getUri();
                        }
                    }
                }
                uploadMessage.onReceiveValue(results);
                uploadMessage = null;
            }
        }
    }
}
""")

# 10. GitHub Actions: .github/workflows/build-apk.yml
with open(os.path.join(workflows_dir, 'build-apk.yml'), 'w', encoding='utf-8') as f:
    f.write("""name: Build Android APK

on:
  push:
    branches: [ main, master ]
  workflow_dispatch:

jobs:
  build:
    runs-on: ubuntu-latest

    steps:
    - name: Checkout Repository
      uses: actions/checkout@v4

    - name: Set up JDK 17
      uses: actions/setup-java@v4
      with:
        java-version: '17'
        distribution: 'temurin'
        cache: gradle

    - name: Grant execute permission for gradlew
      run: chmod +x ./android/gradlew || true

    - name: Build Debug APK
      run: |
        cd android
        gradle assembleDebug --stacktrace || ./gradlew assembleDebug

    - name: Upload APK Artifact
      uses: actions/upload-artifact@v4
      with:
        name: PiranCenter-APK
        path: android/app/build/outputs/apk/debug/*.apk
        retention-days: 30
""")

print("Complete Android Studio & GitHub Actions project generated successfully!")
