package io.github.rijumone.wristless;

import android.appwidget.AppWidgetManager;
import android.content.ComponentName;
import android.content.Context;
import android.content.Intent;
import android.widget.RemoteViews;

/**
 * The "Chrono" home-screen widget. The launcher animates the hour, minute and seconds hands; the 24-hour
 * hand at 3, which turns once a day, is redrawn here every few minutes, the same way as 5 Sports' GMT hand.
 *
 * <p>That redraw is kept cheap: the alarm is not a wakeup alarm, so it never wakes a sleeping phone (it runs
 * when the phone next wakes anyway), and each redraw sends only the hand's image, not the whole face. It is
 * exact if the app may set exact alarms, and otherwise falls within Android's shortest inexact window; the
 * small hand moves a quarter of a degree a minute, so a few minutes either way don't show.
 */
public class ChronoWidgetProvider extends AnalogWidgetProvider {

    private static final String ACTION_SUB24 = "io.github.rijumone.wristless.action.SUB24_TICK";
    /** 4 minutes is 1 degree of the 24-hour hand. */
    private static final long STEP_MS = 4 * 60_000;

    @Override
    Face face() {
        return Face.CHRONO;
    }

    @Override
    void scheduleTicks(Context context) {
        long next = (System.currentTimeMillis() / STEP_MS + 1) * STEP_MS;
        Alarms.next(context, next, tickIntent(context));
    }

    @Override
    void cancelTicks(Context context) {
        Alarms.cancel(context, tickIntent(context));
    }

    @Override
    boolean onTick(Context context, Intent intent) {
        if (!ACTION_SUB24.equals(intent.getAction())) {
            return false;
        }
        AppWidgetManager manager = AppWidgetManager.getInstance(context);
        int[] ids = manager.getAppWidgetIds(new ComponentName(context, ChronoWidgetProvider.class));
        FaceColors colors = ChronoFace.colors(context);
        for (int id : ids) {
            RemoteViews views = new RemoteViews(context.getPackageName(), R.layout.widget_chrono);
            ChronoFace.drawSub24(context, views, dialSizeDp(manager.getAppWidgetOptions(id)), colors);
            manager.partiallyUpdateAppWidget(id, views);
        }
        if (ids.length > 0) {
            scheduleTicks(context);
        }
        return true;
    }

    private Intent tickIntent(Context context) {
        return new Intent(context, ChronoWidgetProvider.class).setAction(ACTION_SUB24);
    }
}
