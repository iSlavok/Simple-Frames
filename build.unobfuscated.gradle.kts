import org.gradle.api.tasks.bundling.AbstractArchiveTask
import org.jetbrains.kotlin.gradle.dsl.JvmTarget
import org.jetbrains.kotlin.gradle.dsl.KotlinVersion
import org.jetbrains.kotlin.gradle.tasks.KotlinCompile

// Build script for the unobfuscated era (Minecraft 26+). No Yarn mappings exist;
// the game ships with Mojang names, so this uses the non-remapping Loom variant.
plugins {
    id("dev.kikugie.stonecutter")
    id("net.fabricmc.fabric-loom") version "1.20.2" // non-remapping variant
    kotlin("jvm") version "2.4.10"
    id("me.modmuss50.mod-publish-plugin") version "2.2.1"
}

data class Unobf(
    val fapi: String,
    val flk: String,
    val runtimeJava: Int,       // Java the game requires at runtime (fabric.mod.json + mixin level)
    // Every Minecraft version this anchor's jar is claimed to run on, ascending.
    val gameVersions: List<String>,
    // Client config screen deps (YACL + ModMenu). Present for every 26.x anchor.
    val yacl: String,
    val modmenu: String,
) {
    // Derived, never hand-written — same rule as the yarn matrix in build.gradle.kts.
    // An open ">=26.2 <27" range keeps loading the jar on patches nobody compiled it
    // against; adding a patch here is a deliberate act, and the release that widens
    // the range is the release that was actually built for it.
    val depends: String get() = ">=${gameVersions.first()} <=${gameVersions.last()}"
}

// Our own bytecode targets 21; Java 21 classes run fine on the game's Java 25
// runtime. The mixin compatibility level must match the game's class version, so
// it uses runtimeJava.
val compileJava = 21

val mcVersion = stonecutter.current.version
val u = when (mcVersion) {
    "26.1.2" -> Unobf(
        fapi = "0.155.5+26.1.2",
        flk = "1.13.13+kotlin.2.4.10",
        runtimeJava = 25,
        gameVersions = listOf("26.1", "26.1.1", "26.1.2"),
        yacl = "3.9.12+26.1-fabric",
        modmenu = "18.0.0",
    )
    "26.2" -> Unobf(
        fapi = "0.161.2+26.2",
        flk = "1.13.13+kotlin.2.4.10",
        runtimeJava = 25,
        gameVersions = listOf("26.2"),
        yacl = "3.9.12+26.2-fabric",
        modmenu = "20.0.5",
    )
    // 26.3 removed AxeItem and turned SoundEvents.AXE_WAX_OFF into a Holder.
    "26.3" -> Unobf(
        fapi = "0.170.0+26.3",
        flk = "1.13.13+kotlin.2.4.10",
        runtimeJava = 25,
        gameVersions = listOf("26.3"),
        yacl = "3.9.12+26.3-fabric",
        modmenu = "21.0.3",
    )
    // 26.4 did the same to HONEYCOMB_WAX_ON and widened SHIELD_BLOCK's type.
    "26.4.1" -> Unobf(
        fapi = "0.170.1+26.4.1",
        flk = "1.13.13+kotlin.2.4.10",
        runtimeJava = 25,
        gameVersions = listOf("26.4", "26.4.1"),
        yacl = "3.9.12+26.4-fabric",
        modmenu = "22.0.0-rc.3",
    )
    else -> error("Unconfigured Minecraft version: $mcVersion")
}

version = "${property("mod_version")}+mc$mcVersion"
group = property("maven_group") as String
base { archivesName.set(property("archives_base_name") as String) }

repositories {
    mavenCentral()
    // YACL (config screen) and ModMenu (the button) both via Modrinth's maven, which
    // serves every build uniformly and with dependency-free POMs.
    maven("https://api.modrinth.com/maven")
    // YACL jar-in-jars quilt-parsers; the dev client needs it on the classpath (see below).
    maven("https://maven.quiltmc.org/repository/release")
}

dependencies {
    minecraft("com.mojang:minecraft:$mcVersion")
    // No mappings() — unobfuscated.
    implementation("net.fabricmc:fabric-loader:${property("loader_version")}")
    implementation("net.fabricmc.fabric-api:fabric-api:${u.fapi}")
    // fabric-language-kotlin is a runtime-only language adapter: our code never
    // references its classes, but the mod depends on it in fabric.mod.json, so the
    // dev client/server needs it on the runtime classpath (runtimeOnly keeps it off
    // the compile classpath). Players supply it themselves at install time.
    runtimeOnly("net.fabricmc:fabric-language-kotlin:${u.flk}")
    // fabric-permissions-api is not published for 26+; commands fall back to the
    // vanilla operator level on this version (see the >=1.22 branch in Permission).

    // Client config screen deps. Optional for users (suggests in fabric.mod.json);
    // needed here only to compile the screen. Non-remapping loom has no
    // modImplementation, and 26.x mods are already Mojmap-named, so add them as plain
    // implementation libraries (mirrors how fabric-api is wired on this node).
    implementation("maven.modrinth:yacl:${u.yacl}")
    implementation("maven.modrinth:modmenu:${u.modmenu}") {
        exclude(group = "net.fabricmc.fabric-api")
    }
    // YACL 3.9.x ships quilt-parsers as a jar-in-jar, which loom does not surface on
    // the dev classpath from a Modrinth jar; the dev client needs it added directly.
    runtimeOnly("org.quiltmc.parsers:gson:0.2.1")
    runtimeOnly("org.quiltmc.parsers:json:0.2.1")

    testImplementation("org.junit.jupiter:junit-jupiter:5.10.2")
    testRuntimeOnly("org.junit.platform:junit-platform-launcher")
}

tasks.test {
    useJUnitPlatform()
}

// This jar is compiled against one Minecraft version but claims a whole band of patches.
// Describe that claim next to the jar: scripts/verify_compat.py and scripts/smoke_server.py
// read it and prove every claimed version, instead of trusting the list above.
val writeCompatManifest by tasks.registering {
    val jarFile = tasks.named<AbstractArchiveTask>("jar").flatMap { it.archiveFile }
    val manifest = layout.buildDirectory.file("compat.json")
    val anchor = mcVersion
    val claimed = u.gameVersions
    inputs.property("claimed", claimed)
    inputs.property("jar", jarFile.map { it.asFile.absolutePath })
    outputs.file(manifest)
    doLast {
        val versions = claimed.joinToString(", ") { "\"$it\"" }
        manifest.get().asFile.writeText(
            """{"jar": "${jarFile.get().asFile.invariantSeparatorsPath}", "anchor": "$anchor", "minecraft": [$versions]}""" + "\n",
        )
    }
}
tasks.named("assemble") { dependsOn(writeCompatManifest) }

tasks.processResources {
    val props = mapOf(
        "version" to project.version,
        "java_level" to u.runtimeJava,
        "minecraft_dep" to u.depends,
        "fabric_api_id" to "fabric-api", // the old "fabric" alias is gone in 26+
        "gui" to true,
    )
    inputs.properties(props)
    filesMatching(listOf("fabric.mod.json", "*.mixins.json")) { expand(props) }
}

tasks.withType<JavaCompile>().configureEach { options.release.set(compileJava) }

tasks.withType<KotlinCompile>().configureEach {
    compilerOptions.jvmTarget.set(JvmTarget.fromTarget(compileJava.toString()))
    compilerOptions.apiVersion.set(KotlinVersion.KOTLIN_2_0) // see build.gradle.kts
}

java {
    withSourcesJar()
    val jv = JavaVersion.toVersion(compileJava)
    sourceCompatibility = jv
    targetCompatibility = jv
}

tasks.jar {
    from(rootProject.file("LICENSE")) { rename { "${it}_${base.archivesName.get()}" } }
}

// Non-remapping build: publish the plain `jar` (there is no remapJar here).
publishMods {
    file.set(tasks.named<AbstractArchiveTask>("jar").flatMap { it.archiveFile })
    version.set(project.version.toString())
    type.set(me.modmuss50.mpp.ReleaseType.STABLE)
    modLoaders.add("fabric")
    changelog.set("See https://github.com/iSlavok/Simple-Frames/releases")
    modrinth {
        projectId.set(providers.gradleProperty("modrinth_id"))
        accessToken.set(providers.environmentVariable("MODRINTH_TOKEN"))
        // Modrinth guesses when this is missing, and rejects projects over it. Server-side only;
        // players can join without the mod.
        environment.set(SERVER_ONLY)
        minecraftVersions.addAll(u.gameVersions)
        requires("fabric-api")
        requires("fabric-language-kotlin")
        // The config screen; the mod works without it.
        optional("modmenu", "yacl")
    }
}
