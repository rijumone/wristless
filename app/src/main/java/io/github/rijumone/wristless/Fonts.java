package io.github.rijumone.wristless;

import android.content.Context;
import android.graphics.Typeface;
import android.util.SparseArray;

/** Bundled fonts, loaded once per process. */
final class Fonts {

    private static final SparseArray<Typeface> CACHE = new SparseArray<>();

    private Fonts() {
    }

    static synchronized Typeface get(Context context, int fontRes) {
        Typeface typeface = CACHE.get(fontRes);
        if (typeface == null) {
            typeface = context.getResources().getFont(fontRes);
            CACHE.put(fontRes, typeface);
        }
        return typeface;
    }
}
