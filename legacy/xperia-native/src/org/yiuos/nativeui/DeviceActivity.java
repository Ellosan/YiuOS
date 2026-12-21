// SPDX-License-Identifier: Apache-2.0
package org.yiuos.nativeui;

import android.app.Activity;
import android.content.ClipData;
import android.content.ClipboardManager;
import android.content.Context;
import android.content.Intent;
import android.graphics.Color;
import android.graphics.Typeface;
import android.graphics.drawable.GradientDrawable;
import android.os.Build;
import android.os.Bundle;
import android.view.View;
import android.widget.Button;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;

public final class DeviceActivity extends Activity {
    private static final int PAPER = 0xfff7f1e9, INK = 0xff30251e, ACCENT = 0xff963c13;
    private int dp(int value) { return Math.round(value * getResources().getDisplayMetrics().density); }
    private TextView label(String value, int sp, int color, boolean bold) {
        TextView view = new TextView(this);
        view.setText(value);
        view.setTextSize(sp);
        view.setTextColor(color);
        view.setTypeface(Typeface.create("sans-serif", bold ? Typeface.BOLD : Typeface.NORMAL));
        return view;
    }
    private void add(LinearLayout layout, View view, int gap) {
        LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(-1, -2);
        lp.bottomMargin = dp(gap);
        layout.addView(view, lp);
    }
    @Override public void onCreate(Bundle state) {
        super.onCreate(state);
        getWindow().setStatusBarColor(PAPER);
        getWindow().setNavigationBarColor(PAPER);
        getWindow().getDecorView().setSystemUiVisibility(
                View.SYSTEM_UI_FLAG_LIGHT_STATUS_BAR | View.SYSTEM_UI_FLAG_LIGHT_NAVIGATION_BAR);
        ScrollView scroll = new ScrollView(this);
        scroll.setFillViewport(true);
        scroll.setBackgroundColor(PAPER);
        LinearLayout root = new LinearLayout(this);
        root.setOrientation(LinearLayout.VERTICAL);
        root.setPadding(dp(24), dp(32), dp(24), dp(24));
        scroll.addView(root);
        setContentView(scroll);
        add(root, label("Yiu System", 34, INK, true), 4);
        add(root, label("Xperia edition · native UI preview", 15, ACCENT, true), 28);
        boolean supported = DevicePolicy.supported(Build.VERSION.SDK_INT, Build.DEVICE, Build.MODEL);
        add(root, label(supported ? "Device target matches" : "Device not supported", 21, INK, true), 8);
        add(root, label("This check does not verify installed hooks or hardware compatibility. "
            + "No system changes are made by opening this app.", 15, INK, false), 18);
        String report = DevicePolicy.report(Build.VERSION.SDK_INT, Build.DEVICE, Build.MODEL,
                Build.VERSION.RELEASE, Build.FINGERPRINT, String.join(", ", Build.SUPPORTED_ABIS));
        TextView info = label(report, 14, INK, false);
        info.setPadding(dp(16), dp(16), dp(16), dp(16));
        GradientDrawable bg = new GradientDrawable();
        bg.setColor(Color.WHITE);
        bg.setCornerRadius(dp(18));
        info.setBackground(bg);
        add(root, info, 12);
        Button copy = new Button(this);
        copy.setText("Copy compatibility report");
        copy.setOnClickListener(v -> {
            ClipboardManager cm = (ClipboardManager) getSystemService(Context.CLIPBOARD_SERVICE);
            if (cm != null) cm.setPrimaryClip(ClipData.newPlainText("Yiu system report", report));
        });
        add(root, copy, 8);
        Button settings = new Button(this);
        settings.setText("Open Android settings");
        settings.setOnClickListener(v -> startActivity(new Intent(android.provider.Settings.ACTION_SETTINGS)));
        add(root, settings, 20);
        add(root, label("To activate: use a verified compatible LSPosed installation; scope only "
            + "System UI and Settings; optionally the compatible Quickstep launcher for Recents. Disable the module and reboot to return to the original interface. "
            + "Do not activate until you have a recoverable backup.", 14, INK, false), 0);
    }
}
