package io.github.rijumone.wristless;

import android.app.AlarmManager;
import android.app.PendingIntent;
import android.content.Context;
import android.content.Intent;

/**
 * The redraw alarms of the faces that redraw more often than once a day: the LCD time of the digital
 * faces, 5 Sports' GMT hand and Chrono's 24-hour hand. None of them is a wakeup alarm.
 *
 * <p>Android cancels an app's exact alarms, without telling it, when the user turns "Alarms &amp;
 * reminders" off, so a face that redraws with exact alarms would stop where it was. Each exact alarm
 * therefore comes with an inexact backup a little later, which the next tick pushes back again. It
 * never fires while the ticks run; once they stop, it runs the tick within about a quarter of an hour,
 * and the face redraws the way it does without the permission.
 */
final class Alarms {

    /** Without the exact-alarm permission: the shortest window Android allows an inexact alarm. */
    static final long WINDOW_MS = 10 * 60_000;
    /** How long after a tick that didn't come the backup may run. */
    private static final long BACKUP_AFTER_MS = 5 * 60_000;

    private static final int TICK = 1;
    private static final int BACKUP = 3;

    private Alarms() {
    }

    /** An exact alarm at the given time, with its backup. Needs canScheduleExactAlarms(). */
    static void exact(Context context, long at, Intent tick) {
        AlarmManager alarms = context.getSystemService(AlarmManager.class);
        alarms.setExact(AlarmManager.RTC, at, pending(context, tick, TICK));
        alarms.setWindow(AlarmManager.RTC, at + BACKUP_AFTER_MS, WINDOW_MS, pending(context, tick, BACKUP));
    }

    /** An inexact alarm in the given window, without a backup. */
    static void inexact(Context context, long at, long window, Intent tick) {
        AlarmManager alarms = context.getSystemService(AlarmManager.class);
        alarms.setWindow(AlarmManager.RTC, at, window, pending(context, tick, TICK));
        alarms.cancel(pending(context, tick, BACKUP));
    }

    /** The next tick, exact if the app may set exact alarms, else within the shortest inexact window. */
    static void next(Context context, long at, Intent tick) {
        if (context.getSystemService(AlarmManager.class).canScheduleExactAlarms()) {
            exact(context, at, tick);
        } else {
            inexact(context, at, WINDOW_MS, tick);
        }
    }

    static void cancel(Context context, Intent tick) {
        AlarmManager alarms = context.getSystemService(AlarmManager.class);
        alarms.cancel(pending(context, tick, TICK));
        alarms.cancel(pending(context, tick, BACKUP));
    }

    private static PendingIntent pending(Context context, Intent tick, int code) {
        return PendingIntent.getBroadcast(context, code, tick,
                PendingIntent.FLAG_IMMUTABLE | PendingIntent.FLAG_UPDATE_CURRENT);
    }
}
