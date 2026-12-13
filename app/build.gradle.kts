plugins {
    id("com.android.application")
}

android {
    namespace = "io.github.rijumone.wristless"
    compileSdk = 35

    defaultConfig {
        applicationId = "io.github.rijumone.wristless"
        // Android 12+: the system animates AnalogClock widgets (including the seconds hand),
        // so no background service is needed.
        minSdk = 31
        targetSdk = 35
        versionCode = 1
        versionName = "0.1.0"
    }

    buildTypes {
        release {
            isMinifyEnabled = false
        }
    }

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
}
