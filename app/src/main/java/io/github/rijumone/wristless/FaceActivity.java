package io.github.rijumone.wristless;

import android.app.Activity;
import android.app.AlertDialog;
import android.app.PendingIntent;
import android.content.ClipData;
import android.content.ClipboardManager;
import android.appwidget.AppWidgetManager;
import android.content.ComponentName;
import android.content.Context;
import android.content.Intent;
import android.graphics.Color;
import android.graphics.drawable.GradientDrawable;
import android.net.Uri;
import android.os.Bundle;
import android.provider.Settings;
import android.view.LayoutInflater;
import android.view.View;
import android.view.ViewGroup;
import android.widget.EditText;
import android.widget.FrameLayout;
import android.widget.GridLayout;
import android.widget.LinearLayout;
import android.widget.TextView;
import android.widget.Toast;

import java.time.Instant;
import java.time.ZoneId;
import java.util.ArrayList;
import java.util.List;
import java.util.Locale;

/** One face: live preview, its printed text, and adding it to the home screen. */
public class FaceActivity extends Activity {

    private static final String EXTRA_FACE = "face";
    private static final float PREVIEW_DP = 300f;

    private Face face;
    private FrameLayout preview;
    private EditText[] fields;
    private FaceColors colors;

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
            field.setText(DialTexts.get(this, slot));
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
            AppWidgetManager manager = getSystemService(AppWidgetManager.class);
            if (manager != null && manager.isRequestPinAppWidgetSupported()) {
                manager.requestPinAppWidget(new ComponentName(this, face.provider), null, null);
            } else {
                Toast.makeText(this, R.string.pin_unsupported, Toast.LENGTH_LONG).show();
            }
        });
        colors = face.colors(this);
        findViewById(R.id.colors_section).setVisibility(colors == null ? View.GONE : View.VISIBLE);
        if (colors != null) {
            findViewById(R.id.reset_colors).setOnClickListener(v -> {
                colors.reset();
                colorsChanged();
            });
            showColorRows();
        }
        if (face == Face.SPORTS) {
            setUpSportsCards();
        }
        findViewById(R.id.allow_exact).setOnClickListener(v -> startActivity(
                new Intent(Settings.ACTION_REQUEST_SCHEDULE_EXACT_ALARM, Uri.parse("package:" + getPackageName()))));
    }

    @Override
    protected void onResume() {
        super.onResume();
        // The permission may have changed in Settings.
        boolean askExact = face.isDigital() && !LcdWidgetProvider.lcdTime(this);
        findViewById(R.id.exact_card).setVisibility(askExact ? View.VISIBLE : View.GONE);
        showPreview();
    }

    /** 5Sports: the GMT hand's time zone, and how to make the seconds hand sweep. */
    private void setUpSportsCards() {
        findViewById(R.id.gmt_card).setVisibility(View.VISIBLE);
        showGmtZone();
        findViewById(R.id.gmt_zone_change).setOnClickListener(v -> chooseGmtZone());

        findViewById(R.id.sweep_card).setVisibility(View.VISIBLE);
        String command = getString(R.string.sweep_command);
        ((TextView) findViewById(R.id.sweep_command)).setText(command);
        findViewById(R.id.sweep_copy).setOnClickListener(v -> {
            getSystemService(ClipboardManager.class).setPrimaryClip(ClipData.newPlainText(command, command));
            Toast.makeText(this, R.string.sweep_copied, Toast.LENGTH_SHORT).show();
        });
    }

    private void showGmtZone() {
        String id = SportsFace.gmtZoneSetting(this);
        ((TextView) findViewById(R.id.gmt_zone_value)).setText(
                id.isEmpty() ? getString(R.string.gmt_zone_local) : zoneLabel(SportsFace.gmtZone(this)));
    }

    /** The phone's zone, UTC, then every region zone by name, each with its current offset. */
    private void chooseGmtZone() {
        List<String> ids = new ArrayList<>();
        ids.add("");
        ids.add("UTC");
        ZoneId.getAvailableZoneIds().stream()
                .filter(id -> id.contains("/") && !id.startsWith("Etc/") && !id.startsWith("SystemV/"))
                .sorted()
                .forEach(ids::add);
        String[] labels = new String[ids.size()];
        for (int i = 0; i < labels.length; i++) {
            labels[i] = ids.get(i).isEmpty() ? getString(R.string.gmt_zone_local) : zoneLabel(ZoneId.of(ids.get(i)));
        }
        new AlertDialog.Builder(this)
                .setTitle(R.string.gmt_zone_title)
                .setItems(labels, (dialog, which) -> {
                    SportsFace.setGmtZone(this, ids.get(which));
                    showGmtZone();
                    face.updateAll(this);
                    showPreview();
                })
                .show();
    }

    private static String zoneLabel(ZoneId zone) {
        String offset = Zones.offsetLabel(zone.getRules().getOffset(Instant.now()));
        String id = zone.getId();
        return "UTC".equals(id) ? id : id.replace('_', ' ') + "  (" + offset + ")";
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
