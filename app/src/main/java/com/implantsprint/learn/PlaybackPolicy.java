package com.implantsprint.learn;

/** Platform-independent bounds and resume rules for the native player. */
final class PlaybackPolicy {
    static final long SAVE_INTERVAL_MS = 5000;
    static final long MAX_OFFSET_MS = 60000;
    private PlaybackPolicy() {}
    static float bounded(float value, float fallback, float min, float max) {
        return Float.isFinite(value) ? Math.max(min, Math.min(max, value)) : fallback;
    }
    static float speed(float v) { return bounded(v, 1f, .25f, 3f); }
    static float font(float v) { return bounded(v, 18f, 10f, 32f); }
    static float volume(float v) { return bounded(v, 1f, 0f, 1f); }
    static int zoom(int v) { return Math.max(0, Math.min(2, v)); }
    static long offset(long v) { return Math.max(-MAX_OFFSET_MS, Math.min(MAX_OFFSET_MS, v)); }
    static String mode(String preferred, boolean ar, boolean en) {
        if ("off".equals(preferred)) return "off";
        if ("dual".equals(preferred) && ar && en) return "dual";
        if ("ar".equals(preferred) && ar) return "ar";
        if ("en".equals(preferred) && en) return "en";
        return en ? "en" : ar ? "ar" : "off";
    }
    static long position(long v, long duration) {
        return duration > 0 ? Math.min(Math.max(v, 0), duration) : Math.max(v, 0);
    }
    static long resume(long explicit, long saved, long duration) {
        if (explicit >= 0) return position(explicit, duration);
        if (duration > 0 && saved >= duration) return 0;
        return position(saved, duration);
    }
    static boolean due(long now, long last) { return now >= last && now - last >= SAVE_INTERVAL_MS; }
}
