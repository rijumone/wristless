package io.github.rijumone.wristless;

import android.app.AlarmManager;
import android.app.PendingIntent;
import android.appwidget.AppWidgetManager;
import android.appwidget.AppWidgetProvider;
import android.content.ComponentName;
import android.content.Context;
import android.content.Intent;
import android.content.res.Configuration;
import android.os.Bundle;
import android.util.SizeF;
import android.util.SparseArray;
import android.widget.RemoteViews;

import java.time.LocalDate;
import java.time.LocalTime;
import java.time.ZoneId;
import java.time.ZonedDateTime;
import java.time.temporal.ChronoUnit;
import java.util.ArrayList;
import java.util.Arrays;

/**
 * A digital face's home-screen widget: World Time, Data Bank, Retro and Retro Black.
 *
 * <p>The seconds run by themselves in the launcher. The LCD time is a bitmap the app redraws each
 * minute, which needs exact alarms ("Alarms &amp; reminders"). The alarm is not a wakeup: while the
 * screen is off it waits, and it runs as soon as the phone wakes. Without the permission the time
 * falls back to a TextClock in a system font, and only the date is redrawn, at midnight (and, for
 * Retro and Retro Black, whose PM sits apart from the time, at noon).
 */
public abstract class LcdWidgetProvider extends AppWidgetProvider {

    /** Redraw a little before the minute turns, so the new minute is up when it does. */
    private static final long LEAD_MS = 300;

    /** The size each widget was last laid out for, so a minute redraw can match it. */
    private static final SparseArray<float[]> DRAWN_AT = new SparseArray<>();

    abstract Face face();

    @Override
    public void onUpdate(Context context, AppWidgetManager manager, int[] appWidgetIds) {
        for (int id : appWidgetIds) {
            update(context, face(), manager, id);
        }
        schedule(context, face());
    }

    @Override
    public void onReceive(Context context, Intent intent) {
        String action = intent.getAction();
        Face face = face();
        if (tickAction(face).equals(action)) {
            if (lcdTime(context)) {
                AppWidgetManager manager = AppWidgetManager.getInstance(context);
                for (int id : ids(context, face, manager)) {
                    float[] size = sizeDp(context, manager.getAppWidgetOptions(id));
                    if (Arrays.equals(size, DRAWN_AT.get(id))) {
                        manager.partiallyUpdateAppWidget(id, face.buildMinute(context, size[0], size[1]));
                    } else {
                        // Turned, resized or a new process: the whole face, laid out for this size.
                        update(context, face, manager, id);
                    }
                }
            } else {
                updateAll(context, face);
            }
            schedule(context, face);
        } else if (Intent.ACTION_TIME_CHANGED.equals(action) || Intent.ACTION_TIMEZONE_CHANGED.equals(action)
                || Intent.ACTION_MY_PACKAGE_REPLACED.equals(action)
                || AlarmManager.ACTION_SCHEDULE_EXACT_ALARM_PERMISSION_STATE_CHANGED.equals(action)) {
            updateAll(context, face);
            schedule(context, face);
        } else {
            super.onReceive(context, intent);
        }
    }

    @Override
    public void onDisabled(Context context) {
        context.getSystemService(AlarmManager.class).cancel(tickIntent(context, face()));
    }

    @Override
    public void onAppWidgetOptionsChanged(Context context, AppWidgetManager manager, int id, Bundle options) {
        update(context, face(), manager, id);
    }

    /** Whether the app may redraw the LCD time every minute. */
    static boolean lcdTime(Context context) {
        return context.getSystemService(AlarmManager.class).canScheduleExactAlarms();
    }

    /** Redraws every widget of the face and sets the next redraw. */
    static void updateAll(Context context, Face face) {
        AppWidgetManager manager = AppWidgetManager.getInstance(context);
        int[] ids = ids(context, face, manager);
        for (int id : ids) {
            update(context, face, manager, id);
        }
        if (ids.length > 0) {
            schedule(context, face);
        }
    }

    private static int[] ids(Context context, Face face, AppWidgetManager manager) {
        return manager.getAppWidgetIds(new ComponentName(context, face.provider));
    }

    private static void update(Context context, Face face, AppWidgetManager manager, int id) {
        float[] size = sizeDp(context, manager.getAppWidgetOptions(id));
        RemoteViews views = face.buildLcd(context, size[0], size[1], lcdTime(context));
        views.setOnClickPendingIntent(R.id.widget_root, FaceActivity.openIntent(context, face));
        manager.updateAppWidget(id, views);
        DRAWN_AT.put(id, size);
    }

    /** The next minute with exact alarms, else the next midnight (or noon, for the PM of Retro and Retro Black). */
    private static void schedule(Context context, Face face) {
        AlarmManager alarms = context.getSystemService(AlarmManager.class);
        if (alarms.canScheduleExactAlarms()) {
            ZonedDateTime shown = WorldFace.displayTime().truncatedTo(ChronoUnit.MINUTES);
            long next = shown.plusMinutes(1).toInstant().toEpochMilli() - LEAD_MS;
            alarms.setExact(AlarmManager.RTC, next, tickIntent(context, face));
        } else {
            ZoneId zone = ZoneId.systemDefault();
            LocalDate today = LocalDate.now(zone);
            long next = today.plusDays(1).atStartOfDay(zone).toInstant().toEpochMilli();
            if ((face == Face.RETRO || face == Face.RETRO_BLACK) && LocalTime.now(zone).getHour() < 12) {
                next = today.atTime(12, 0).atZone(zone).toInstant().toEpochMilli();
            }
            alarms.setWindow(AlarmManager.RTC, next + 1_000, 60_000, tickIntent(context, face));
        }
    }

    private static String tickAction(Face face) {
        return "io.github.rijumone.wristless.action." + face.name() + "_TICK";
    }

    private static PendingIntent tickIntent(Context context, Face face) {
        Intent intent = new Intent(context, face.provider).setAction(tickAction(face));
        return PendingIntent.getBroadcast(context, 1, intent,
                PendingIntent.FLAG_IMMUTABLE | PendingIntent.FLAG_UPDATE_CURRENT);
    }

    /**
     * Width and height in dp. The launcher reports a size for each orientation; this takes the one
     * for the orientation the screen is in (the widest in landscape, the tallest in portrait), so
     * a face taller than it is wide isn't cut off on a landscape home screen.
     */
    private static float[] sizeDp(Context context, Bundle options) {
        boolean landscape = context.getResources().getConfiguration().orientation
                == Configuration.ORIENTATION_LANDSCAPE;
        ArrayList<SizeF> sizes = options.getParcelableArrayList(AppWidgetManager.OPTION_APPWIDGET_SIZES, SizeF.class);
        if (sizes != null && !sizes.isEmpty()) {
            SizeF best = sizes.get(0);
            for (SizeF size : sizes) {
                float ratio = size.getWidth() / size.getHeight(), bestRatio = best.getWidth() / best.getHeight();
                if (landscape ? ratio > bestRatio : ratio < bestRatio) {
                    best = size;
                }
            }
            return new float[]{best.getWidth(), best.getHeight()};
        }
        int width = options.getInt(landscape ? AppWidgetManager.OPTION_APPWIDGET_MAX_WIDTH
                : AppWidgetManager.OPTION_APPWIDGET_MIN_WIDTH);
        int height = options.getInt(landscape ? AppWidgetManager.OPTION_APPWIDGET_MIN_HEIGHT
                : AppWidgetManager.OPTION_APPWIDGET_MAX_HEIGHT);
        return width > 0 && height > 0 ? new float[]{width, height} : new float[]{180f, 190f};
    }
}
