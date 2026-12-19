package io.github.rijumone.wristless;

import android.appwidget.AppWidgetManager;
import android.content.ComponentName;
import android.content.Context;
import android.content.Intent;
import android.widget.RemoteViews;

/**
 * The "5 Sports" home-screen widget. The launcher animates the hour, minute and seconds hands; the
 * GMT hand, which turns once a day, is redrawn here every few minutes.
 *
 * <p>That redraw is kept cheap: the alarm is not a wakeup alarm, so it never wakes a sleeping
 * phone (it runs when the phone next wakes anyway), and each redraw sends only the GMT hand's
 * image, not the whole face. The hand moves a quarter of a degree a minute, so a step of a few
 * minutes is too small to see.
 */
public class SportsWidgetProvider extends AnalogWidgetProvider {

    private static final String ACTION_GMT = "io.github.rijumone.wristless.action.GMT_TICK";
    /** 4 minutes is 1 degree of the GMT hand. */
    private static final long STEP_MS = 4 * 60_000;

    @Override
    Face face() {
        return Face.SPORTS;
    }

    @Override
    void scheduleTicks(Context context) {
        long next = (System.currentTimeMillis() / STEP_MS + 1) * STEP_MS;
        Alarms.next(context, next, gmtIntent(context));
    }

    @Override
    void cancelTicks(Context context) {
        Alarms.cancel(context, gmtIntent(context));
    }

    @Override
    boolean onTick(Context context, Intent intent) {
        if (!ACTION_GMT.equals(intent.getAction())) {
            return false;
        }
        AppWidgetManager manager = AppWidgetManager.getInstance(context);
        int[] ids = manager.getAppWidgetIds(new ComponentName(context, SportsWidgetProvider.class));
        FaceColors colors = SportsFace.colors(context);
        for (int id : ids) {
            RemoteViews views = new RemoteViews(context.getPackageName(), R.layout.widget_sports);
            SportsFace.drawGmt(context, views, dialSizeDp(manager.getAppWidgetOptions(id)), colors);
            manager.partiallyUpdateAppWidget(id, views);
        }
        if (ids.length > 0) {
            scheduleTicks(context);
        }
        return true;
    }

    private Intent gmtIntent(Context context) {
        return new Intent(context, SportsWidgetProvider.class).setAction(ACTION_GMT);
    }
}
