plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
}

android {
    namespace = "com.wuyu.inventory"
    compileSdk = 35

    compileOptions {\n        sourceCompatibility = JavaVersion.VERSION_17\n        targetCompatibility = JavaVersion.VERSION_17\n    }\n\n    kotlinOptions {\n        jvmTarget = "17"\n    }\n\n    defaultConfig {
        applicationId = "com.wuyu.inventory"
        minSdk = 24
        targetSdk = 35
        versionCode = 1
        versionName = "2.2.0"
    }
}
