package io.github.rijumone.wristless;

import android.app.AlarmManager;
import android.app.PendingIntent;
import android.appwidget.AppWidgetManager;
import android.appwidget.AppWidgetProvider;
import android.content.ComponentName;
import android.content.Context;
import android.content.Intent;
import android.os.Build;
import android.os.Bundle;
import android.util.SizeF;
import android.widget.RemoteViews;

import java.time.LocalDate;
import java.time.ZoneId;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.Map;

/**
 * A home-screen widget for an analog face. The system animates the AnalogClock hands by itself;
 * this provider lays out the dial for the widget's size and redraws the date just after midnight
 * and whenever the clock or time zone changes.
 */
public abstract class AnalogWidgetProvider extends AppWidgetProvider {

    private static final String ACTION_NEW_DAY = "io.github.rijumone.wristless.action.NEW_DAY";
    /** How late the midnight redraw may run; an inexact window needs no exact-alarm permission. */
    private static final long MIDNIGHT_WINDOW_MS = 60_000;
    /** More sizes than a launcher should report; each costs a set of bitmaps. */
    private static final int MAX_SIZES = 4;

    abstract Face face();

    /** For a face with more to redraw than the date, e.g. a 24-hour hand: schedules its next redraw. */
    void scheduleTicks(Context context) {
    }

    void cancelTicks(Context context) {
    }

    /** Handles a broadcast scheduleTicks asked for; returns false for any other. */
    boolean onTick(Context context, Intent intent) {
        return false;
    }

    @Override
    public void onUpdate(Context context, AppWidgetManager manager, int[] appWidgetIds) {
        for (int id : appWidgetIds) {
            update(context, manager, id, face());
        }
        scheduleMidnight(context);
        scheduleTicks(context);
    }

    @Override
    public void onReceive(Context context, Intent intent) {
        String action = intent.getAction();
        if (ACTION_NEW_DAY.equals(action) || Intent.ACTION_TIME_CHANGED.equals(action)
                || Intent.ACTION_TIMEZONE_CHANGED.equals(action)
                || Intent.ACTION_MY_PACKAGE_REPLACED.equals(action)) {
            updateAll(context, face());
            scheduleMidnight(context);
            scheduleTicks(context);
        } else if (!onTick(context, intent)) {
            super.onReceive(context, intent);
        }
    }

    @Override
    public void onDisabled(Context context) {
        context.getSystemService(AlarmManager.class).cancel(newDayIntent(context));
        cancelTicks(context);
    }

    @Override
    public void onAppWidgetOptionsChanged(Context context, AppWidgetManager manager, int id, Bundle options) {
        update(context, manager, id, face());
    }

    private void scheduleMidnight(Context context) {
        ZoneId zone = Zones.of(context, face());
        long midnight = LocalDate.now(zone).plusDays(1).atStartOfDay(zone).toInstant().toEpochMilli();
        context.getSystemService(AlarmManager.class)
                .setWindow(AlarmManager.RTC, midnight + 1_000, MIDNIGHT_WINDOW_MS, newDayIntent(context));
    }

    private PendingIntent newDayIntent(Context context) {
        Intent intent = new Intent(context, getClass()).setAction(ACTION_NEW_DAY);
        return PendingIntent.getBroadcast(context, 0, intent,
                PendingIntent.FLAG_IMMUTABLE | PendingIntent.FLAG_UPDATE_CURRENT);
    }

    /** Redraws every widget of the face and sets its alarms again, e.g. after its time zone changes. */
    static void refresh(Context context, Face face) {
        context.sendBroadcast(new Intent(context, face.provider).setAction(ACTION_NEW_DAY));
    }

    /** Redraws every widget of the face, e.g. after its text or colours change. */
    static void updateAll(Context context, Face face) {
        AppWidgetManager manager = AppWidgetManager.getInstance(context);
        for (int id : manager.getAppWidgetIds(new ComponentName(context, face.provider))) {
            update(context, manager, id, face);
        }
    }

    private static void update(Context context, AppWidgetManager manager, int id, Face face) {
        Bundle options = manager.getAppWidgetOptions(id);
        ArrayList<SizeF> sizes = sizes(options);
        if (face.aspect > 1f && sizes != null && sizes.size() > 1 && sizes.size() <= MAX_SIZES) {
            // A tall face that fits one orientation would be cut off in the other: send one for each
            // size, and the launcher shows the one that fits.
            Map<SizeF, RemoteViews> bySize = new HashMap<>();
            for (SizeF size : sizes) {
                bySize.put(size, build(context, face, Math.min(size.getWidth(), size.getHeight() / face.aspect)));
            }
            manager.updateAppWidget(id, new RemoteViews(bySize));
        } else {
            manager.updateAppWidget(id, build(context, face, dialWidthDp(options, face.aspect)));
        }
    }

    private static RemoteViews build(Context context, Face face, float widthDp) {
        RemoteViews views = face.build(context, widthDp);
        views.setOnClickPendingIntent(R.id.widget_root, FaceActivity.openIntent(context, face));
        return views;
    }

    /**
     * The sizes the launcher reports for the widget, or null. The typed getter is new in Android 13;
     * Android 12 has only the old one, so calling the new one there would crash the widget.
     */
    @SuppressWarnings("deprecation")
    static ArrayList<SizeF> sizes(Bundle options) {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU) {
            return options.getParcelableArrayList(AppWidgetManager.OPTION_APPWIDGET_SIZES, SizeF.class);
        }
        return options.getParcelableArrayList(AppWidgetManager.OPTION_APPWIDGET_SIZES);
    }

    /** The size of a round or square dial, which fills the smaller side of the widget. */
    static float dialSizeDp(Bundle options) {
        return dialWidthDp(options, 1f);
    }

    /**
     * The widest dial of this aspect (height over width) that fits the widget. Uses the portrait size
     * the launcher reports.
     */
    static float dialWidthDp(Bundle options, float aspect) {
        ArrayList<SizeF> sizes = sizes(options);
        if (sizes != null && !sizes.isEmpty()) {
            SizeF size = sizes.get(0);
            return Math.min(size.getWidth(), size.getHeight() / aspect);
        }
        int width = options.getInt(AppWidgetManager.OPTION_APPWIDGET_MIN_WIDTH);
        int height = options.getInt(AppWidgetManager.OPTION_APPWIDGET_MAX_HEIGHT);
        float dial = Math.min(width, height / aspect);
        return dial > 0 ? dial : 150f;
    }
}
