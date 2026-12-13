package io.github.rijumone.wristless;

import android.app.Activity;
import android.content.ActivityNotFoundException;
import android.content.Intent;
import android.net.Uri;
import android.os.Bundle;
import android.view.View;
import android.view.ViewGroup;
import android.widget.FrameLayout;
import android.widget.LinearLayout;
import android.widget.TextView;

/** The list of faces. */
public class MainActivity extends Activity {

    private static final float THUMB_DP = 150f;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setContentView(R.layout.activity_main);
        findViewById(R.id.request_face).setOnClickListener(v -> open(R.string.community_request_url));
        findViewById(R.id.share_setup).setOnClickListener(v -> open(R.string.community_share_url));
    }

    private void open(int urlRes) {
        try {
            startActivity(new Intent(Intent.ACTION_VIEW, Uri.parse(getString(urlRes))));
        } catch (ActivityNotFoundException ignored) {
            // No browser: nothing to do.
        }
    }

    @Override
    protected void onResume() {
        super.onResume();
        LinearLayout list = findViewById(R.id.faces);
        list.removeAllViews();
        float density = getResources().getDisplayMetrics().density;
        for (Face face : Face.values()) {
            View item = getLayoutInflater().inflate(R.layout.item_face, list, false);
            ((TextView) item.findViewById(R.id.name)).setText(face.nameRes);
            ((TextView) item.findViewById(R.id.description)).setText(face.descriptionRes);
            FrameLayout thumb = item.findViewById(R.id.thumb);
            ViewGroup.LayoutParams lp = thumb.getLayoutParams();
            lp.width = Math.round(THUMB_DP * density);
            lp.height = Math.round(THUMB_DP * face.aspect * density);
            thumb.setLayoutParams(lp);
            thumb.addView(face.build(this, THUMB_DP).apply(this, thumb));
            item.setOnClickListener(v -> startActivity(FaceActivity.intent(this, face)));
            list.addView(item);
        }
    }
}
