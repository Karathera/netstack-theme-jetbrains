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
    commandLine("python3", "tools/build.py")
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
