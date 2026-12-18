package io.github.rijumone.wristless;

import android.app.Activity;
import android.app.AlertDialog;
import android.appwidget.AppWidgetManager;
import android.appwidget.AppWidgetProviderInfo;
import android.content.Context;
import android.content.Intent;
import android.net.Uri;
import android.os.Bundle;
import android.provider.Settings;

/**
 * Asks for the exact-alarm permission as a World Time, Data Bank, Retro or Retro Black widget is added from
 * the launcher's widget list (it is those widgets' configuration activity). The widget is always added;
 * the dialog only offers the permission, and closes at once when it is already allowed or was just
 * declined on the face screen.
 */
public class ExactAlarmActivity extends Activity {

    private static final String PREFS = "exact_alarm";
    private static final String KEY_DECLINED_AT = "declined_at";
    /** How long a "not now" on the face screen also covers the launcher's own prompt. */
    private static final long DECLINE_GRACE_MS = 2 * 60_000L;

    private Face face;
    private boolean inSettings;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        int id = getIntent().getIntExtra(AppWidgetManager.EXTRA_APPWIDGET_ID, AppWidgetManager.INVALID_APPWIDGET_ID);
        // Keep the widget whatever happens here: a cancelled result would make the launcher drop it.
        setResult(RESULT_OK, new Intent().putExtra(AppWidgetManager.EXTRA_APPWIDGET_ID, id));
        face = faceOf(id);
        if (savedInstanceState != null) {
            inSettings = savedInstanceState.getBoolean("in_settings");
        }
        if (inSettings) {
            return;
        }
        if (LcdWidgetProvider.lcdTime(this) || recentlyDeclined(this)) {
            done();
            return;
        }
        dialog(this)
                .setPositiveButton(R.string.exact_allow, (d, w) -> {
                    inSettings = true;
                    startActivity(settingsIntent(this));
                })
                .setNegativeButton(R.string.exact_not_now, (d, w) -> {
                    markDeclined(this);
                    done();
                })
                .setOnCancelListener(d -> {
                    markDeclined(this);
                    done();
                })
                .show();
    }

    @Override
    protected void onResume() {
        super.onResume();
        if (inSettings && !isFinishing()) {
            // Back from Settings: allowed or not, the widget is drawn to match.
            if (!LcdWidgetProvider.lcdTime(this)) {
                markDeclined(this);
            }
            done();
        }
    }

    @Override
    protected void onSaveInstanceState(Bundle outState) {
        super.onSaveInstanceState(outState);
        outState.putBoolean("in_settings", inSettings);
    }

    /** Draws the new widget (the system leaves its first update to this activity) and closes. */
    private void done() {
        if (face != null) {
            face.updateAll(this);
        }
        finish();
    }

    private Face faceOf(int id) {
        AppWidgetProviderInfo info = AppWidgetManager.getInstance(this).getAppWidgetInfo(id);
        if (info != null) {
            for (Face f : Face.values()) {
                if (f.provider.getName().equals(info.provider.getClassName())) {
                    return f;
                }
            }
        }
        return null;
    }

    /** The question, shared with the face screen's "Add to home screen". */
    static AlertDialog.Builder dialog(Context context) {
        return new AlertDialog.Builder(context)
                .setTitle(R.string.exact_add_title)
                .setMessage(R.string.exact_add_body);
    }

    static Intent settingsIntent(Context context) {
        return new Intent(Settings.ACTION_REQUEST_SCHEDULE_EXACT_ALARM, Uri.parse("package:" + context.getPackageName()));
    }

    static void markDeclined(Context context) {
        context.getSharedPreferences(PREFS, MODE_PRIVATE).edit()
                .putLong(KEY_DECLINED_AT, System.currentTimeMillis()).apply();
    }

    private static boolean recentlyDeclined(Context context) {
        long at = context.getSharedPreferences(PREFS, MODE_PRIVATE).getLong(KEY_DECLINED_AT, 0);
        long age = System.currentTimeMillis() - at;
        return age >= 0 && age < DECLINE_GRACE_MS;
    }
}
