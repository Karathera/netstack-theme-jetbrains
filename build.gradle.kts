plugins {
    id("org.jetbrains.intellij.platform") version "2.20.1"
}

group = providers.gradleProperty("pluginGroup").get()
version = providers.gradleProperty("pluginVersion").get()

repositories {
    mavenCentral()
    intellijPlatform { defaultRepositories() }
}

dependencies {
    intellijPlatform { intellijIdea(providers.gradleProperty("platformVersion")) }
}

// Theme files are generated from palette.json; regenerate before every resource copy so they can't go stale.
val generateThemes by tasks.registering(Exec::class) {
    // Windows usually has `py` or `python`, not `python3`; override with -Ppython=... or in gradle.properties.
    val python = providers.gradleProperty("python").orElse(
        if (System.getProperty("os.name").startsWith("Windows")) "py" else "python3"
    )
    commandLine(python.get(), "-B", "tools/build.py")
    inputs.file("palette.json")
    inputs.dir("tools")
    outputs.dir("src/main/resources/themes")
}
tasks.processResources { dependsOn(generateThemes) }

intellijPlatform {
    pluginConfiguration {
        version = providers.gradleProperty("pluginVersion")
        ideaVersion {
            sinceBuild = "233"
            untilBuild = provider { null }
        }
    }
    publishing {
        token = providers.environmentVariable("PUBLISH_TOKEN")
    }
    pluginVerification {
        ides { recommended() }
    }
}
