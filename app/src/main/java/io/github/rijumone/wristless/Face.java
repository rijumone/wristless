package io.github.rijumone.wristless;

import android.content.Context;
import android.widget.RemoteViews;

/** The faces the app offers, each a home-screen widget with its own editable text. */
enum Face {
    DIVER(R.string.face_diver, R.string.face_diver_description, DiverWidgetProvider.class,
            DialTexts.DIVER_SLOTS, 1f),
    WORLD(R.string.face_world, R.string.face_world_description, WorldWidgetProvider.class,
            DialTexts.WORLD_SLOTS, WorldGeometry.FACE_H / WorldGeometry.FACE_W),
    OCTAGON(R.string.face_octagon, R.string.face_octagon_description, OctagonWidgetProvider.class,
            DialTexts.OCTAGON_SLOTS, 1f),
    SPORTS(R.string.face_sports, R.string.face_sports_description, SportsWidgetProvider.class,
            DialTexts.SPORTS_SLOTS, 1f),
    DATABANK(R.string.face_databank, R.string.face_databank_description, DataBankWidgetProvider.class,
            DialTexts.DATABANK_SLOTS, DataBankGeometry.FACE_H / DataBankGeometry.FACE_W),
    ROMAN(R.string.face_roman, R.string.face_roman_description, RomanWidgetProvider.class,
            DialTexts.ROMAN_SLOTS, 1f),
    RETRO(R.string.face_retro, R.string.face_retro_description, RetroWidgetProvider.class,
            DialTexts.RETRO_SLOTS, RetroGeometry.FACE_H / RetroGeometry.FACE_W),
    RETRO_BLACK(R.string.face_retroblack, R.string.face_retroblack_description, RetroBlackWidgetProvider.class,
            DialTexts.RETRO_BLACK_SLOTS, RetroBlackGeometry.FACE_H / RetroBlackGeometry.FACE_W),
    SOLAR(R.string.face_solar, R.string.face_solar_description, SolarWidgetProvider.class,
            DialTexts.SOLAR_SLOTS, 1f),
    DUO(R.string.face_duo, R.string.face_duo_description, DuoWidgetProvider.class,
            DialTexts.DUO_SLOTS, DuoFace.FACE_H / DuoFace.FACE_W),
    MOON(R.string.face_moon, R.string.face_moon_description, MoonWidgetProvider.class,
            DialTexts.MOON_SLOTS, MoonGeometry.FACE_H / MoonGeometry.FACE_W),
    REEF(R.string.face_reef, R.string.face_reef_description, ReefWidgetProvider.class,
            DialTexts.REEF_SLOTS, 1f),
    CHRONO(R.string.face_chrono, R.string.face_chrono_description, ChronoWidgetProvider.class,
            DialTexts.CHRONO_SLOTS, 1f),
    SUNSET(R.string.face_sunset, R.string.face_sunset_description, SunsetWidgetProvider.class,
            DialTexts.SUNSET_SLOTS, 1f),
    CIRCUIT(R.string.face_circuit, R.string.face_circuit_description, CircuitWidgetProvider.class,
            DialTexts.CIRCUIT_SLOTS, 1f);

    final int nameRes;
    final int descriptionRes;
    final Class<?> provider;
    final DialTexts.Slot[] slots;
    /** Height over width. */
    final float aspect;

    Face(int nameRes, int descriptionRes, Class<?> provider, DialTexts.Slot[] slots, float aspect) {
        this.nameRes = nameRes;
        this.descriptionRes = descriptionRes;
        this.provider = provider;
        this.slots = slots;
        this.aspect = aspect;
    }

    /** The face as the widget draws it, widthDp wide. */
    RemoteViews build(Context context, float widthDp) {
        switch (this) {
            case DIVER:
                return DiverFace.build(context, widthDp);
            case OCTAGON:
                return OctagonFace.build(context, widthDp);
            case SPORTS:
                return SportsFace.build(context, widthDp);
            case ROMAN:
                return RomanFace.build(context, widthDp);
            case SOLAR:
                return SolarFace.build(context, widthDp);
            case DUO:
                return DuoFace.build(context, widthDp);
            case MOON:
                return MoonFace.build(context, widthDp);
            case REEF:
                return ReefFace.build(context, widthDp);
            case CHRONO:
                return ChronoFace.build(context, widthDp);
            case SUNSET:
                return SunsetFace.build(context, widthDp);
            case CIRCUIT:
                return CircuitFace.build(context, widthDp);
            default:
                return buildLcd(context, widthDp, widthDp * aspect, LcdWidgetProvider.lcdTime(context));
        }
    }

    /** A digital face at the given size; with lcdTime false the time is a TextClock. */
    RemoteViews buildLcd(Context context, float widthDp, float heightDp, boolean lcdTime) {
        if (this == DATABANK) {
            return DataBankFace.build(context, widthDp, heightDp, lcdTime);
        }
        if (this == RETRO) {
            return RetroFace.build(context, widthDp, heightDp, lcdTime);
        }
        if (this == RETRO_BLACK) {
            return RetroBlackFace.build(context, widthDp, heightDp, lcdTime);
        }
        return WorldFace.build(context, widthDp, heightDp, lcdTime);
    }

    /** What a digital face changes from one minute to the next. */
    RemoteViews buildMinute(Context context, float widthDp, float heightDp) {
        if (this == DATABANK) {
            return DataBankFace.buildMinute(context, widthDp, heightDp);
        }
        if (this == RETRO) {
            return RetroFace.buildMinute(context, widthDp, heightDp);
        }
        if (this == RETRO_BLACK) {
            return RetroBlackFace.buildMinute(context, widthDp, heightDp);
        }
        return WorldFace.buildMinute(context, widthDp, heightDp);
    }

    /** Whether the face draws its time in LCD digits, which needs minute redraws. */
    boolean isDigital() {
        return this == WORLD || this == DATABANK || this == RETRO || this == RETRO_BLACK;
    }

    /** The face's colour choices, or null if it has none. */
    FaceColors colors(Context context) {
        switch (this) {
            case DIVER:
                return DiverFace.colors(context);
            case OCTAGON:
                return OctagonFace.colors(context);
            case SPORTS:
                return SportsFace.colors(context);
            case ROMAN:
                return RomanFace.colors(context);
            case SOLAR:
                return SolarFace.colors(context);
            case DUO:
                return DuoFace.colors(context);
            case MOON:
                return MoonFace.colors(context);
            case REEF:
                return ReefFace.colors(context);
            case CHRONO:
                return ChronoFace.colors(context);
            case SUNSET:
                return SunsetFace.colors(context);
            case CIRCUIT:
                return CircuitFace.colors(context);
            default:
                return null;
        }
    }

    void updateAll(Context context) {
        if (isDigital()) {
            LcdWidgetProvider.updateAll(context, this);
        } else {
            AnalogWidgetProvider.updateAll(context, this);
        }
    }
}
