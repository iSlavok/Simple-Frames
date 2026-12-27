pluginManagement {
    repositories {
        maven("https://maven.fabricmc.net/") { name = "Fabric" }
        maven("https://maven.kikugie.dev/releases") { name = "KikuGie" }
        gradlePluginPortal()
        mavenCentral()
    }
}

plugins {
    id("dev.kikugie.stonecutter") version "0.10.1"
}

stonecutter {
    kotlinController = true
    centralScript = "build.gradle.kts"
    create(rootProject) {
        // Each anchor's jar covers a whole patch band via the version range in
        // fabric.mod.json. Split points follow the APIs this mod actually touches:
        // DataComponents (1.20.5), the Entity#damage +ServerWorld param (1.21.2),
        // and the Java level bumps.
        //
        // Two of the splits exist for intermediary churn rather than a source-level API
        // change — the same yarn names compile fine, but Fabric re-issued the underlying
        // intermediary ids, so a jar built against the newer anchor dies with a
        // NoSuchMethodError on the older patches:
        //   1.21.3  — ServerWorld#spawnParticles was re-issued in 1.21.4.
        //   1.21.4  — PlayerEntity#isCreative was re-issued in 1.21.5, so neither
        //             1.21.2-1.21.3 nor 1.21.4 can use the 1.21.8 jar.
        //   1.21.11 — command permissions moved from integer op levels to named
        //             permissions (net.minecraft.command.permission), removing
        //             ServerCommandSource#hasPermissionLevel that the 1.21.10 jar calls.
        // scripts/check.sh proves every claimed patch resolves.
        versions(
            "1.18.2", "1.19.4", "1.20.4", "1.20.6", "1.21.1",
            "1.21.3", "1.21.4", "1.21.8", "1.21.10", "1.21.11",
        )
        // Minecraft 26+ is unobfuscated and needs JDK 25 + a non-remapping toolchain, so it
        // lives in its own build script. The daemon is pinned to 25 in
        // gradle/gradle-daemon-jvm.properties. Fail loudly on anything older: quietly
        // leaving these nodes out would make a release that is missing versions.
        check(JavaVersion.current() >= JavaVersion.VERSION_25) {
            "Building every version needs a JDK 25 Gradle daemon, this is ${JavaVersion.current()}"
        }
        for (mc in listOf("26.1.2", "26.2", "26.3", "26.4.1")) {
            version(mc, mc).buildscript = "build.unobfuscated.gradle.kts"
        }
        vcsVersion = "1.21.8"
    }
}

rootProject.name = "simple-frames"

// IDE visibility only — lists the standalone plugin build's tasks (e.g. runServer)
// without pulling it into the root build. CI builds it with `./gradlew -p plugin build`.
includeBuild("plugin")
