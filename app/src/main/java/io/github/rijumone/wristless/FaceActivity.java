package io.github.rijumone.wristless;

import android.app.Activity;
import android.app.AlertDialog;
import android.app.PendingIntent;
import android.appwidget.AppWidgetManager;
import android.content.ComponentName;
import android.content.Context;
import android.content.Intent;
import android.graphics.Color;
import android.graphics.drawable.GradientDrawable;
import android.os.Bundle;
import android.text.Editable;
import android.text.TextWatcher;
import android.view.LayoutInflater;
import android.view.View;
import android.view.ViewGroup;
import android.widget.ArrayAdapter;
import android.widget.EditText;
import android.widget.FrameLayout;
import android.widget.GridLayout;
import android.widget.LinearLayout;
import android.widget.ListView;
import android.widget.RadioGroup;
import android.widget.Switch;
import android.widget.TextView;
import android.widget.Toast;

import java.time.ZoneId;
import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import java.util.function.Consumer;

/** One face: live preview, its printed text, and adding it to the home screen. */
public class FaceActivity extends Activity {

    private static final String EXTRA_FACE = "face";
    private static final float PREVIEW_DP = 300f;

    private Face face;
    private FrameLayout preview;
    private EditText[] fields;
    private FaceColors colors;
    /** Set while the alarms setting is open from "Add to home screen". */
    private boolean pinAfterSettings;

    /** Colours offered in the chooser; any other can be typed as hex. */
    private static final int[] PALETTE = {
            0xFF0C0D0F, 0xFF2B2D31, 0xFF5A5E64, 0xFFCDD0D3, 0xFFF4F4F0, 0xFFE9ECE6,
            0xFFD4AF37, 0xFFC9A27E, 0xFFB76E79, 0xFF6E4B32, 0xFFE8DCC0, 0xFFC6F2C4,
            0xFF1B2A4A, 0xFF243E8C, 0xFF3E7CC9, 0xFF7FB2E5, 0xFF1F6F6A, 0xFF2F5D3A,
            0xFF6B7A3A, 0xFF8E1F2A, 0xFFD9283A, 0xFFE8762C, 0xFFF2C230, 0xFF6A3F8F,
    };

    /** Opens this screen for a face; used by the widgets when tapped. */
    static PendingIntent openIntent(Context context, Face face) {
        Intent intent = new Intent(context, FaceActivity.class).putExtra(EXTRA_FACE, face.name())
                .setFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_CLEAR_TOP);
        return PendingIntent.getActivity(context, face.ordinal(), intent,
                PendingIntent.FLAG_IMMUTABLE | PendingIntent.FLAG_UPDATE_CURRENT);
    }

    static Intent intent(Context context, Face face) {
        return new Intent(context, FaceActivity.class).putExtra(EXTRA_FACE, face.name());
    }

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        String name = getIntent().getStringExtra(EXTRA_FACE);
        face = name == null ? Face.DIVER : Face.valueOf(name);
        setContentView(R.layout.activity_face);
        ((TextView) findViewById(R.id.title)).setText(face.nameRes);
        ((TextView) findViewById(R.id.description)).setText(face.descriptionRes);
        preview = findViewById(R.id.preview);
        ViewGroup.LayoutParams lp = preview.getLayoutParams();
        float density = getResources().getDisplayMetrics().density;
        lp.width = Math.round(PREVIEW_DP * density);
        lp.height = Math.round(PREVIEW_DP * face.aspect * density);
        preview.setLayoutParams(lp);

        LinearLayout container = findViewById(R.id.fields);
        LayoutInflater inflater = getLayoutInflater();
        fields = new EditText[face.slots.length];
        for (int i = 0; i < face.slots.length; i++) {
            DialTexts.Slot slot = face.slots[i];
            TextView label = (TextView) inflater.inflate(R.layout.dial_text_label, container, false);
            label.setText(slot.labelRes);
            EditText field = (EditText) inflater.inflate(R.layout.dial_text_field, container, false);
            field.setId(View.generateViewId());
            field.setText(DialTexts.stored(this, slot));
            label.setLabelFor(field.getId());
            container.addView(label);
            container.addView(field);
            fields[i] = field;
        }

        findViewById(R.id.save).setOnClickListener(v -> {
            for (int i = 0; i < face.slots.length; i++) {
                DialTexts.set(this, face.slots[i], fields[i].getText().toString());
            }
            face.updateAll(this);
            showPreview();
            Toast.makeText(this, R.string.saved, Toast.LENGTH_SHORT).show();
        });
        findViewById(R.id.reset).setOnClickListener(v -> {
            for (int i = 0; i < face.slots.length; i++) {
                fields[i].setText(DialTexts.getDefault(this, face.slots[i]));
            }
        });
        findViewById(R.id.add_widget).setOnClickListener(v -> {
            if (face.isDigital() && !LcdWidgetProvider.lcdTime(this)) {
                // Ask before adding, so the widget starts out in LCD digits.
                ExactAlarmActivity.dialog(this)
                        .setPositiveButton(R.string.exact_allow, (d, w) -> {
                            pinAfterSettings = true;
                            startActivity(ExactAlarmActivity.settingsIntent(this));
                        })
                        .setNegativeButton(R.string.exact_add_anyway, (d, w) -> {
                            ExactAlarmActivity.markDeclined(this);
                            pin();
                        })
                        .show();
            } else {
                pin();
            }
        });
        if (face == Face.WORLD) {
            ((TextView) findViewById(R.id.zone_body)).setText(R.string.zone_body_world);
        }
        showZone();
        findViewById(R.id.zone_change).setOnClickListener(v -> chooseZone(R.string.zone_title,
                getString(R.string.zone_phone), id -> {
                    Zones.set(this, face, id);
                    showZone();
                    if (face.isDigital()) {
                        face.updateAll(this);
                    } else {
                        AnalogWidgetProvider.refresh(this, face);
                    }
                    showPreview();
                }));
        colors = face.colors(this);
        findViewById(R.id.colors_section).setVisibility(colors == null ? View.GONE : View.VISIBLE);
        if (colors != null) {
            findViewById(R.id.reset_colors).setOnClickListener(v -> {
                colors.reset();
                colorsChanged();
            });
            showColorRows();
        }
        findViewById(R.id.presets_title).setVisibility(colors == null ? View.INVISIBLE : View.VISIBLE);
        showPresets();
        findViewById(R.id.reset_defaults).setOnClickListener(v -> new AlertDialog.Builder(this)
                .setTitle(R.string.reset_defaults)
                .setMessage(colors == null ? R.string.reset_defaults_text : R.string.reset_defaults_colors_text)
                .setPositiveButton(R.string.reset, (d, w) -> resetDefaults())
                .setNegativeButton(android.R.string.cancel, null)
                .show());
        if (face == Face.SPORTS) {
            setUpSportsCards();
        } else if (face == Face.CIRCUIT) {
            setUpBadgeFlipCard();
        }
        if (Backlight.has(face)) {
            setUpBacklightCard();
        }
        findViewById(R.id.allow_exact).setOnClickListener(v -> startActivity(ExactAlarmActivity.settingsIntent(this)));
    }

    private void pin() {
        AppWidgetManager manager = getSystemService(AppWidgetManager.class);
        if (manager != null && manager.isRequestPinAppWidgetSupported()) {
            manager.requestPinAppWidget(new ComponentName(this, face.provider), null, null);
        } else {
            Toast.makeText(this, R.string.pin_unsupported, Toast.LENGTH_LONG).show();
        }
    }

    @Override
    protected void onResume() {
        super.onResume();
        if (pinAfterSettings) {
            // Back from the alarms setting: add the widget either way.
            pinAfterSettings = false;
            if (!LcdWidgetProvider.lcdTime(this)) {
                ExactAlarmActivity.markDeclined(this);
            }
            pin();
        }
        // The permission may have changed in Settings.
        boolean askExact = face.isDigital() && !LcdWidgetProvider.lcdTime(this);
        findViewById(R.id.exact_card).setVisibility(askExact ? View.VISIBLE : View.GONE);
        showPreview();
    }

    /** 5 Sports: the GMT hand's time zone. */
    private void setUpSportsCards() {
        findViewById(R.id.gmt_card).setVisibility(View.VISIBLE);
        showGmtZone();
        findViewById(R.id.gmt_zone_change).setOnClickListener(v -> chooseGmtZone());
    }

    /** Circuit: whether the badge's letters are drawn upside down. */
    private void setUpBadgeFlipCard() {
        findViewById(R.id.badge_flip_card).setVisibility(View.VISIBLE);
        Switch flip = findViewById(R.id.badge_flip_switch);
        flip.setChecked(CircuitFace.badgeFlipSetting(this));
        flip.setOnCheckedChangeListener((v, on) -> {
            CircuitFace.setBadgeFlip(this, on);
            face.updateAll(this);
            showPreview();
        });
    }

    /** An LCD face's backlight, for all its widgets: Auto (with the phone's dark mode), On or Off. */
    private void setUpBacklightCard() {
        findViewById(R.id.backlight_card).setVisibility(View.VISIBLE);
        int[] ids = {R.id.backlight_auto, R.id.backlight_on, R.id.backlight_off};      // as Backlight.Mode
        RadioGroup choice = findViewById(R.id.backlight_choice);
        choice.check(ids[Backlight.get(this, face).ordinal()]);
        choice.setOnCheckedChangeListener((group, id) -> {
            for (int i = 0; i < ids.length; i++) {
                if (ids[i] == id) {
                    Backlight.set(this, face, Backlight.Mode.values()[i]);
                }
            }
            face.updateAll(this);
            showPreview();
        });
    }

    private void showGmtZone() {
        String id = SportsFace.gmtZoneSetting(this);
        ((TextView) findViewById(R.id.gmt_zone_value)).setText(
                id.isEmpty() ? getString(R.string.gmt_zone_local) : Zones.label(SportsFace.gmtZone(this)));
    }

    private void chooseGmtZone() {
        chooseZone(R.string.gmt_zone_title, getString(R.string.gmt_zone_local), id -> {
            SportsFace.setGmtZone(this, id);
            showGmtZone();
            face.updateAll(this);
            showPreview();
        });
    }

    /** The face's zone, and the city it puts in the upper text's empty field as a hint. */
    private void showZone() {
        String id = Zones.chosen(this, face);
        ((TextView) findViewById(R.id.zone_value)).setText(
                id.isEmpty() ? getString(R.string.zone_phone) : Zones.label(ZoneId.of(id)));
        for (int i = 0; i < face.slots.length; i++) {
            String city = DialTexts.zoneCity(this, face.slots[i]);
            if (city != null) {
                fields[i].setHint(city);
            } else {
                fields[i].setHint(R.string.hint_brand);
            }
        }
    }

    /** One zone in the chooser; the list filters on its label. */
    private static final class ZoneChoice {
        final String id;
        final String label;

        ZoneChoice(String id, String label) {
            this.id = id;
            this.label = label;
        }

        @Override
        public String toString() {
            return label;
        }
    }

    /**
     * Chooses a time zone: the first choice (stored as ""), UTC, then a city for every zone, by name, with a field to
     * search them.
     */
    private void chooseZone(int titleRes, String first, Consumer<String> chosen) {
        List<ZoneChoice> choices = new ArrayList<>();
        choices.add(new ZoneChoice("", first));
        for (String id : Zones.choices(this)) {
            choices.add(new ZoneChoice(id, Zones.label(ZoneId.of(id))));
        }
        ArrayAdapter<ZoneChoice> adapter = new ArrayAdapter<>(this, android.R.layout.simple_list_item_1, choices);
        float density = getResources().getDisplayMetrics().density;
        LinearLayout box = new LinearLayout(this);
        box.setOrientation(LinearLayout.VERTICAL);
        int pad = Math.round(20 * density);
        box.setPadding(pad, Math.round(8 * density), pad, 0);
        EditText search = new EditText(this);
        search.setHint(R.string.zone_search);
        search.setSingleLine(true);
        search.setImportantForAutofill(View.IMPORTANT_FOR_AUTOFILL_NO);
        box.addView(search);
        ListView list = new ListView(this);
        list.setAdapter(adapter);
        int height = Math.round(Math.min(440 * density, getResources().getDisplayMetrics().heightPixels * 0.55f));
        box.addView(list, new LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, height));
        AlertDialog dialog = new AlertDialog.Builder(this)
                .setTitle(titleRes)
                .setView(box)
                .setNegativeButton(android.R.string.cancel, null)
                .create();
        search.addTextChangedListener(new TextWatcher() {
            @Override
            public void beforeTextChanged(CharSequence text, int start, int count, int after) {
            }

            @Override
            public void onTextChanged(CharSequence text, int start, int before, int count) {
            }

            @Override
            public void afterTextChanged(Editable text) {
                adapter.getFilter().filter(text);
            }
        });
        list.setOnItemClickListener((parent, view, position, rowId) -> {
            chosen.accept(adapter.getItem(position).id);
            dialog.dismiss();
        });
        dialog.show();
    }

    /** The palettes, two to a row, with the one in use highlighted. */
    private void showPresets() {
        GridLayout grid = findViewById(R.id.presets);
        grid.removeAllViews();
        int margin = Math.round(4 * getResources().getDisplayMetrics().density);
        for (Presets.Preset preset : Presets.of(face)) {
            TextView chip = (TextView) getLayoutInflater().inflate(R.layout.preset_chip, grid, false);
            chip.setText(preset.nameRes);
            chip.setSelected(colors.matches(preset));
            chip.setOnClickListener(v -> {
                colors.apply(preset);
                colorsChanged();
            });
            GridLayout.LayoutParams lp = new GridLayout.LayoutParams(
                    GridLayout.spec(GridLayout.UNDEFINED, GridLayout.FILL),
                    GridLayout.spec(GridLayout.UNDEFINED, GridLayout.FILL, 1f));
            lp.width = 0;
            lp.setMargins(margin, margin, margin, margin);
            grid.addView(chip, lp);
        }
    }

    /** Puts the face's colours and printed text back to their defaults, here and on its widgets. */
    private void resetDefaults() {
        // Changing a focused field scrolls to it, away from the preview.
        findViewById(R.id.content).requestFocus();
        for (int i = 0; i < face.slots.length; i++) {
            String text = DialTexts.getDefault(this, face.slots[i]);
            DialTexts.set(this, face.slots[i], text);
            fields[i].setText(text);
        }
        if (colors == null) {
            face.updateAll(this);
            showPreview();
        } else {
            colors.reset();
            colorsChanged();
        }
        Toast.makeText(this, R.string.reset_done, Toast.LENGTH_SHORT).show();
    }

    private void showColorRows() {
        LinearLayout rows = findViewById(R.id.color_rows);
        rows.removeAllViews();
        float density = getResources().getDisplayMetrics().density;
        for (AnalogFace.Section section : colors.sections()) {
            View row = getLayoutInflater().inflate(R.layout.color_row, rows, false);
            ((TextView) row.findViewById(R.id.color_label)).setText(section.labelRes);
            int color = colors.get(section.key);
            row.findViewById(R.id.color_swatch).setBackground(swatch(color, density));
            ((TextView) row.findViewById(R.id.color_hex)).setText(hex(color));
            row.setContentDescription(getString(section.labelRes) + ", " + hex(color));
            row.setOnClickListener(v -> chooseColor(section));
            rows.addView(row);
        }
    }

    private void chooseColor(AnalogFace.Section section) {
        float density = getResources().getDisplayMetrics().density;
        View content = getLayoutInflater().inflate(R.layout.color_dialog, null);
        GridLayout grid = content.findViewById(R.id.palette);
        EditText hexField = content.findViewById(R.id.hex);
        hexField.setText(hex(colors.get(section.key)));
        AlertDialog dialog = new AlertDialog.Builder(this)
                .setTitle(section.labelRes)
                .setView(content)
                .setPositiveButton(R.string.color_use, (d, w) -> {
                    Integer c = parseHex(hexField.getText().toString());
                    if (c == null) {
                        Toast.makeText(this, R.string.color_bad_hex, Toast.LENGTH_SHORT).show();
                    } else {
                        applyColor(section, c);
                    }
                })
                .setNeutralButton(R.string.color_default, (d, w) -> applyColor(section, section.defaultColor))
                .setNegativeButton(android.R.string.cancel, null)
                .create();
        int size = Math.round(40 * density), margin = Math.round(4 * density);
        for (int c : PALETTE) {
            View chip = new View(this);
            GridLayout.LayoutParams lp = new GridLayout.LayoutParams();
            lp.width = size;
            lp.height = size;
            lp.setMargins(margin, margin, margin, margin);
            chip.setLayoutParams(lp);
            chip.setBackground(swatch(c, density));
            chip.setContentDescription(hex(c));
            chip.setOnClickListener(v -> {
                applyColor(section, c);
                dialog.dismiss();
            });
            grid.addView(chip);
        }
        dialog.show();
    }

    private void applyColor(AnalogFace.Section section, int color) {
        colors.set(section.key, color);
        colorsChanged();
    }

    private void colorsChanged() {
        face.updateAll(this);
        showPresets();
        showColorRows();
        showPreview();
    }

    private static GradientDrawable swatch(int color, float density) {
        GradientDrawable d = new GradientDrawable();
        d.setColor(color);
        d.setCornerRadius(6 * density);
        d.setStroke(Math.round(density), 0x66FFFFFF);
        return d;
    }

    private static String hex(int color) {
        return String.format(Locale.ROOT, "#%06X", color & 0xFFFFFF);
    }

    private static Integer parseHex(String text) {
        String t = text.trim();
        if (!t.startsWith("#")) {
            t = "#" + t;
        }
        if (!t.matches("#[0-9a-fA-F]{6}")) {
            return null;
        }
        return Color.parseColor(t);
    }

    /** Renders the same RemoteViews the widget uses, at a fixed size. */
    private void showPreview() {
        preview.removeAllViews();
        preview.addView(face.build(this, PREVIEW_DP).apply(this, preview));
    }
}
