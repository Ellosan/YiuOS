// SPDX-License-Identifier: Apache-2.0
package org.yiuos.nativeui;

import android.app.Activity;
import android.content.Context;
import android.util.TypedValue;
import android.graphics.drawable.InsetDrawable;
import android.content.res.ColorStateList;
import android.graphics.Color;
import android.graphics.Typeface;
import android.graphics.drawable.Drawable;
import android.graphics.drawable.GradientDrawable;
import android.graphics.drawable.LayerDrawable;
import android.graphics.drawable.RippleDrawable;
import android.os.Build;
import android.view.View;
import android.view.ViewGroup;
import android.widget.ImageView;
import android.widget.SeekBar;
import android.widget.TextClock;
import android.widget.TextView;
import java.lang.reflect.Field;
import java.util.Collections;
import java.util.HashSet;
import java.util.Set;

import de.robv.android.xposed.IXposedHookLoadPackage;
import de.robv.android.xposed.XC_MethodHook;
import de.robv.android.xposed.XposedBridge;
import de.robv.android.xposed.XposedHelpers;
import de.robv.android.xposed.callbacks.XC_LoadPackage;

/**
 * Native API 29 appearance changes. No overlays over other apps, no input
 * interception, no replacement of the keyguard, privacy controls or power actions.
 * Hook targets are based on ResurrectionRemix's ten branch. Forks may differ.
 */
public final class NativeHooks implements IXposedHookLoadPackage {
    private static final int COPPER_DARK = 0xff983b10;
    private static final int COPPER_LIGHT = 0xffffc08c;
    private static final Set<String> LOGGED = Collections.synchronizedSet(new HashSet<String>());
    private static final String SYS = "com.android.systemui.";

    private interface Change { void apply(XC_MethodHook.MethodHookParam param) throws Throwable; }

    @Override public void handleLoadPackage(XC_LoadPackage.LoadPackageParam load) {
        if (!DevicePolicy.inScope(load.packageName)) return;
        if (!DevicePolicy.supported(Build.VERSION.SDK_INT, Build.DEVICE, Build.MODEL)) {
            logOnce("Unsupported SDK/device; no UI hooks");
            return;
        }
        if (!load.packageName.equals(load.processName)) return;
        if ("com.android.systemui".equals(load.packageName)) systemUi(load.classLoader);
        else if ("com.android.settings".equals(load.packageName)) settings(load.classLoader);
        else recents(load.classLoader);
    }

    private static void logOnce(String s) {
        if (LOGGED.add(s)) XposedBridge.log("YiuSystem: " + s);
    }

    private static XC_MethodHook after(String key, Change change) {
        return new XC_MethodHook() {
            @Override protected void afterHookedMethod(MethodHookParam param) {
                if (param.hasThrowable()) return;
                try { change.apply(param); }
                catch (Throwable problem) {
                    // Do not leak notification content, device identifiers or stack traces.
                    logOnce(key + " skipped: " + problem.getClass().getSimpleName());
                }
            }
        };
    }

    private static void hook(ClassLoader cl, String name, String method, Change change,
                             Object... types) {
        String key = name + "#" + method;
        try {
            Class<?> clazz = XposedHelpers.findClass(name, cl);
            Object[] args = new Object[types.length + 1];
            System.arraycopy(types, 0, args, 0, types.length);
            args[types.length] = after(key, change);
            XposedHelpers.findAndHookMethod(clazz, method, args);
            logOnce(key + " registered");
        } catch (Throwable problem) {
            logOnce(key + " absent: " + problem.getClass().getSimpleName());
        }
    }

    private static void constructors(ClassLoader cl, String name, Change change) {
        try {
            Class<?> c = XposedHelpers.findClass(name, cl);
            XposedBridge.hookAllConstructors(c, after(name + "#ctor", change));
            logOnce(name + "#ctor registered");
        } catch (Throwable problem) {
            logOnce(name + "#ctor absent: " + problem.getClass().getSimpleName());
        }
    }

    private static Object field(Object target, String name) {
        if (target == null) return null;
        for (Class<?> c = target.getClass(); c != null; c = c.getSuperclass()) {
            try {
                Field f = c.getDeclaredField(name);
                f.setAccessible(true);
                return f.get(target);
            } catch (NoSuchFieldException ignored) {
                // Inherited fields are common in ROM forks.
            } catch (ReflectiveOperationException | RuntimeException error) { return null; }
        }
        return null;
    }

    private static View view(Object target, String name) {
        Object object = field(target, name);
        return object instanceof View ? (View) object : null;
    }

    private static float dp(View v, float amount) {
        return amount * v.getResources().getDisplayMetrics().density;
    }

    private static int copperFor(int oldColor) {
        return Color.luminance(oldColor | 0xff000000) > 0.42 ? COPPER_LIGHT : COPPER_DARK;
    }

    private static GradientDrawable rounded(View v, int color, float r) {
        GradientDrawable result = new GradientDrawable();
        result.setColor(color);
        result.setCornerRadius(dp(v, r));
        return result;
    }

    // Preserve all original colors, theme tints, ripple states and layout. Never
    // replace a stateful or unknown drawable with a generic rectangle.
    private static void roundExisting(Drawable d, float r, boolean topOnly) {
        if (d instanceof GradientDrawable) {
            GradientDrawable g = (GradientDrawable) d;
            if (topOnly) g.setCornerRadii(new float[]{r,r,r,r,0,0,0,0});
            else g.setCornerRadius(r);
        } else if (d instanceof LayerDrawable) {
            LayerDrawable layers = (LayerDrawable) d;
            for (int i=0; i<layers.getNumberOfLayers(); i++) {
                roundExisting(layers.getDrawable(i), r, topOnly);
            }
        }
    }

    private static void roundView(View v, float r, boolean topOnly) {
        if (v == null || v.getBackground() == null) return;
        roundExisting(v.getBackground().mutate(), dp(v, r), topOnly);
        v.invalidate();
    }

    private static void type(View v, String family, int style) {
        if (v instanceof TextView) ((TextView) v).setTypeface(Typeface.create(family, style));
    }

    private static void clockChildren(View view) {
        if (view == null) return;
        if (view instanceof TextClock) type(view, "sans-serif-light", Typeface.NORMAL);
        if (view instanceof ViewGroup) {
            ViewGroup group = (ViewGroup) view;
            for (int i=0; i<group.getChildCount(); i++) clockChildren(group.getChildAt(i));
        }
    }

    private static void slider(View root) {
        if (root == null) return;
        if (root instanceof SeekBar) {
            SeekBar seek = (SeekBar) root;
            ColorStateList original = seek.getProgressTintList();
            int originalColor = original == null ? 0xff983b10 : original.getDefaultColor();
            ColorStateList tint = new ColorStateList(
                new int[][]{new int[]{-android.R.attr.state_enabled},new int[]{}},
                new int[]{original == null ? 0xff888888
                    : original.getColorForState(new int[]{-android.R.attr.state_enabled}, originalColor),
                    copperFor(originalColor)});
            seek.setProgressTintList(tint);
            seek.setThumbTintList(tint);
        }
        if (root instanceof ViewGroup) {
            ViewGroup group = (ViewGroup) root;
            for (int i=0; i<group.getChildCount(); i++) slider(group.getChildAt(i));
        }
    }

    private static void systemUi(ClassLoader cl) {
        final String tile = SYS + "qs.tileimpl.QSTileBaseView";
        constructors(cl, tile, p -> {
            View bg = view(p.thisObject, "mBg");
            if (!(bg instanceof ImageView)) return;
            ImageView image = (ImageView) bg;
            Drawable old = image.getDrawable();
            if (old == null) return;
            GradientDrawable shape = rounded(bg, Color.WHITE, 14);
            shape.setSize(Math.max(1, old.getIntrinsicWidth()), Math.max(1, old.getIntrinsicHeight()));
            shape.setTint(Color.TRANSPARENT);
            image.setImageDrawable(shape);
        });
        // Android Tile.STATE_ACTIVE == 2. Disabled and unavailable colors are not changed.
        hook(cl, tile, "getCircleColor", p -> {
            if ((Integer)p.args[0] == 2 && p.getResult() instanceof Integer) {
                p.setResult(copperFor((Integer)p.getResult()));
            }
        }, int.class);

        hook(cl, SYS + "qs.QSContainerImpl", "onFinishInflate", p ->
                roundView(view(p.thisObject, "mBackground"), 24, false));
        hook(cl, SYS + "qs.QSContainerImpl", "updateResources", p ->
                roundView(view(p.thisObject, "mBackground"), 24, false));
        hook(cl, SYS + "qs.QuickStatusBarHeader", "onFinishInflate", p -> {
            type(view(p.thisObject, "mClockView"), "sans-serif-medium", Typeface.NORMAL);
            type(view(p.thisObject, "mDateView"), "sans-serif-medium", Typeface.NORMAL);
        });
        hook(cl, SYS + "qs.QSPanel", "onAttachedToWindow", p ->
                slider(view(p.thisObject, "mBrightnessView")));

        // Native notification background rounds; preserve zero-valued grouped corners.
        final String notification = SYS + "statusbar.notification.row.NotificationBackgroundView";
        try {
            Class<?> c = XposedHelpers.findClass(notification, cl);
            XposedHelpers.findAndHookMethod(c, "setRoundness", float.class, float.class,
                new XC_MethodHook() {
                    @Override protected void beforeHookedMethod(MethodHookParam p) {
                        try {
                            if (!(p.thisObject instanceof View)) return;
                            float top = (Float)p.args[0], bottom = (Float)p.args[1];
                            float radius = dp((View)p.thisObject, 18);
                            if (top > 0) p.args[0] = Math.max(top, radius);
                            if (bottom > 0) p.args[1] = Math.max(bottom, radius);
                        } catch (Throwable problem) { logOnce("Notification radius unchanged"); }
                    }
                });
            logOnce(notification + "#setRoundness registered");
        } catch (Throwable problem) {
            logOnce(notification + "#setRoundness absent: " + problem.getClass().getSimpleName());
        }

        hook(cl, "com.android.keyguard.KeyguardStatusView", "onFinishInflate",
                p -> clockChildren(view(p.thisObject, "mClockView")));
        hook(cl, SYS + "statusbar.policy.Clock", "onAttachedToWindow",
                p -> type((View)p.thisObject, "sans-serif-medium", Typeface.NORMAL));

        final String volume = SYS + "volume.VolumeDialogImpl";
        hook(cl, volume, "initDialog", p -> {
            roundView(view(p.thisObject, "mDialogRowsView"), 22, false);
            roundView(view(p.thisObject, "mRinger"), 18, false);
            slider(view(p.thisObject, "mDialogRowsView"));
        });
        try {
            Class<?> row = XposedHelpers.findClass(volume + "$VolumeRow", cl);
            hook(cl, volume, "updateVolumeRowSliderH", p ->
                    slider(view(p.args[0], "slider")), row, boolean.class, int.class);
        } catch (Throwable problem) {
            logOnce(volume + "#VolumeRow unavailable");
        }

        hook(cl, SYS + "globalactions.GlobalActionsLayout", "setBackgrounds", p -> {
            Object owner = p.thisObject;
            // Keep each background's stock theme color, and keep native action
            // items, dismiss listeners, emergency call and accessibility.
            Object list = XposedHelpers.callMethod(owner, "getListView");
            Object separated = XposedHelpers.callMethod(owner, "getSeparatedView");
            if (owner instanceof View) {
                View parent = (View)owner;
                themePowerPanel(parent, list, "global_actions_grid_background");
                themePowerPanel(parent, separated, "global_actions_separated_background");
            }
        });
    }

    private static void themePowerPanel(View parent, Object obj, String resourceName) {
        if (!(obj instanceof View)) return;
        int id = parent.getResources().getIdentifier(resourceName, "color", "com.android.systemui");
        if (id == 0) return;
        View panel = (View)obj;
        int original = parent.getResources().getColor(id, parent.getContext().getTheme());
        int l=panel.getPaddingLeft(), t=panel.getPaddingTop(), r=panel.getPaddingRight(), b=panel.getPaddingBottom();
        panel.setBackground(rounded(panel, original, 24));
        panel.setPadding(l,t,r,b);
    }

    private static void recents(ClassLoader cl) {
        // Android Q Quickstep owns the native Overview screen, not SystemUI.
        // If RR uses a different launcher, the class will not exist and is skipped.
        hook(cl, "com.android.quickstep.util.TaskCornerRadius", "get", p -> {
            if (!(p.args[0] instanceof Context) || !(p.getResult() instanceof Float)) return;
            Context context = (Context)p.args[0];
            float target = 20 * context.getResources().getDisplayMetrics().density;
            float original = (Float)p.getResult();
            if (original > 0) p.setResult(Math.max(original, target));
        }, Context.class);
    }

    private static void preferenceCard(View row) {
        if (row == null || !row.isClickable() || !row.isEnabled()) return;
        // The native row controls focus, clicks, text, icons and accessibility.
        // Use the host theme for contrast, not hardcoded light backgrounds.
        TypedValue bg = new TypedValue();
        if (!row.getContext().getTheme().resolveAttribute(android.R.attr.colorBackground, bg, true)) return;
        int base;
        if (bg.type >= TypedValue.TYPE_FIRST_COLOR_INT && bg.type <= TypedValue.TYPE_LAST_COLOR_INT) {
            base = bg.data;
        } else if (bg.resourceId != 0) {
            base = row.getResources().getColor(bg.resourceId, row.getContext().getTheme());
        } else return;
        if (Color.alpha(base) < 255) return;
        boolean light = Color.luminance(base) > 0.5;
        int color = Color.rgb(
            Math.min(255, Math.max(0, Color.red(base) + (light ? -7 : 12))),
            Math.min(255, Math.max(0, Color.green(base) + (light ? -10 : 10))),
            Math.min(255, Math.max(0, Color.blue(base) + (light ? -13 : 8))));
        GradientDrawable surface = rounded(row, color, 18);
        RippleDrawable touch = new RippleDrawable(
            ColorStateList.valueOf(light ? 0x20000000 : 0x25ffffff), surface, null);
        int x = Math.round(dp(row, 6)), y = Math.round(dp(row, 2));
        int left=row.getPaddingLeft(), top=row.getPaddingTop(),
            right=row.getPaddingRight(), bottom=row.getPaddingBottom();
        row.setBackground(new InsetDrawable(touch, x, y, x, y));
        row.setPadding(left, top, right, bottom);
    }

    private static void settings(ClassLoader cl) {
        final String homepage = "com.android.settings.homepage.SettingsHomepageActivity";
        hook(cl, homepage, "onCreate", p -> {
            Activity activity = (Activity)p.thisObject;
            View root = activity.findViewById(android.R.id.content);
            if (root == null) return;
            // Change the real Settings header, not its navigation or preference state.
            root.post(() -> {
                try {
                    for (String id : new String[]{"search_bar", "search_bar_container", "search_action_bar"}) {
                        int res = root.getResources().getIdentifier(id, "id", "com.android.settings");
                        if (res != 0) roundView(root.findViewById(res), 24, false);
                    }
                } catch (Throwable problem) { logOnce("Settings search styling skipped"); }
            });
        }, android.os.Bundle.class);

        for (String prefix : new String[]{"androidx.preference.", "android.support.v7.preference."}) {
            try {
                Class<?> holder = XposedHelpers.findClass(prefix + "PreferenceViewHolder", cl);
                hook(cl, prefix + "Preference", "onBindViewHolder",
                        p -> preferenceCard(view(p.args[0], "itemView")), holder);
            } catch (Throwable problem) {
                logOnce(prefix + " preference API absent");
            }
        }

        // AOSP Settings' dashboard tiles use RecyclerView view holders. Apply
        // rounded, subtle cards to real rows, preserving all click delegates.
        String adapter = "com.android.settings.dashboard.DashboardAdapter";
        try {
            Class<?> c = XposedHelpers.findClass(adapter, cl);
            XposedBridge.hookAllMethods(c, "onBindViewHolder", after(adapter + "#bind", p -> {
                if (p.args.length < 2) return;
                View item = view(p.args[0], "itemView");
                if (item == null) return;
                roundView(item, 16, false);
            }));
            logOnce(adapter + "#bind registered");
        } catch (Throwable problem) {
            logOnce(adapter + "#bind absent; retaining stock Settings");
        }
    }
}
