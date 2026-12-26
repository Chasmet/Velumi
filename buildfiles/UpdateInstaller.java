package com.sync30.velumi.preview49;

import android.app.Activity;
import android.content.ActivityNotFoundException;
import android.content.Context;
import android.content.Intent;
import android.content.pm.PackageInfo;
import android.content.pm.PackageManager;
import android.content.pm.Signature;
import android.net.Uri;
import android.os.Build;
import android.provider.Settings;

import java.io.File;
import java.util.Arrays;
import java.util.HashSet;
import java.util.Locale;

/** Android-only bridge for the explicitly requested update of the preview build. */
public final class UpdateInstaller {
    private static final String APP_ID = "com.sync30.velumi.preview49";
    private UpdateInstaller() {}

    @SuppressWarnings("deprecation")
    private static Signature[] currentSigners(PackageInfo info) {
        if (Build.VERSION.SDK_INT >= 28) {
            return info.signingInfo == null ? null : info.signingInfo.getApkContentsSigners();
        }
        return info.signatures;
    }

    private static boolean sameSigners(Signature[] oldKeys, Signature[] newKeys) {
        return oldKeys != null && newKeys != null && oldKeys.length != 0
            && oldKeys.length == newKeys.length
            && new HashSet<>(Arrays.asList(oldKeys)).equals(new HashSet<>(Arrays.asList(newKeys)));
    }

    @SuppressWarnings("deprecation")
    private static long version(PackageInfo info) {
        return Build.VERSION.SDK_INT >= 28 ? info.getLongVersionCode() : info.versionCode;
    }

    /** Called by JavaClassWrapper. Never install silently, and never decide the result for Android. */
    @SuppressWarnings("deprecation")
    public static String install(Activity activity, String absolutePath) {
        if (activity == null || activity.isFinishing() || activity.isDestroyed()) return "UNAVAILABLE";
        if (absolutePath == null || !new File(absolutePath).isAbsolute()) return "INVALID_FILE";
        try {
            File files = activity.getFilesDir().getCanonicalFile();
            File updates = new File(files, "updates");
            File apk = new File(absolutePath).getCanonicalFile();
            if (!updates.equals(apk.getParentFile()) || !apk.isFile() || !apk.canRead()
                    || apk.length() <= 0L || !apk.getName().toLowerCase(Locale.ROOT).endsWith(".apk")) {
                return "INVALID_FILE";
            }
            PackageManager pm = activity.getPackageManager();
            int flags = Build.VERSION.SDK_INT >= 28
                ? PackageManager.GET_SIGNING_CERTIFICATES : PackageManager.GET_SIGNATURES;
            PackageInfo incoming = pm.getPackageArchiveInfo(apk.getPath(), flags);
            if (!APP_ID.equals(activity.getPackageName()) || incoming == null || !APP_ID.equals(incoming.packageName))
                return "INVALID_PACKAGE";
            PackageInfo installed = pm.getPackageInfo(APP_ID, flags);
            if (!sameSigners(currentSigners(installed), currentSigners(incoming))) return "INVALID_SIGNATURE";
            if (version(incoming) <= version(installed)) return "NOT_NEWER";
            if (Build.VERSION.SDK_INT >= 26 && !pm.canRequestPackageInstalls()) {
                Intent settings = new Intent(Settings.ACTION_MANAGE_UNKNOWN_APP_SOURCES,
                        Uri.parse("package:" + APP_ID));
                activity.startActivity(settings);
                return "PERMISSION_REQUIRED";
            }
            // The official Godot 4.8 release already includes AndroidX and its non-exported provider.
            Uri uri = (Uri) Class.forName("androidx.core.content.FileProvider")
                .getMethod("getUriForFile", Context.class, String.class, File.class)
                .invoke(null, activity, APP_ID + ".fileprovider", apk);
            if (uri == null || !"content".equals(uri.getScheme())
                    || !(APP_ID + ".fileprovider").equals(uri.getAuthority())) return "UNAVAILABLE";
            Intent confirm = new Intent(Intent.ACTION_VIEW);
            confirm.setDataAndType(uri, "application/vnd.android.package-archive");
            confirm.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION);
            activity.startActivity(confirm);
            return "INSTALL_REQUESTED";
        } catch (ActivityNotFoundException | ReflectiveOperationException e) {
            return "UNAVAILABLE";
        } catch (Exception e) {
            return "ERROR";
        }
    }
}

