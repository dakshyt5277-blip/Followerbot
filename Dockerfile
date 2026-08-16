# Use Ubuntu 22.04 as base (Lightweight & Stable)
FROM ubuntu:22.04

# Set environment variables
ENV DEBIAN_FRONTEND=noninteractive
ENV ANDROID_HOME=/opt/android-sdk
ENV PATH=$ANDROID_HOME/cmdline-tools/bin:$ANDROID_HOME/platform-tools:$PATH
ENV JAVA_HOME=/usr/lib/jvm/java-11-openjdk-amd64

# Install dependencies
RUN apt-get update && apt-get install -y \
    openjdk-11-jdk \
    wget \
    unzip \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Install Android SDK Command Line Tools
RUN mkdir -p "$ANDROID_HOME/cmdline-tools" \
    && wget -q https://dl.google.com/android/repository/commandlinetools-linux-9123335_latest.zip \
    -O /tmp/cmdline-tools.zip \
    && unzip -q /tmp/cmdline-tools.zip -d "$ANDROID_HOME/cmdline-tools" \
    && mv "$ANDROID_HOME/cmdline-tools/cmdline-tools" "$ANDROID_HOME/cmdline-tools/latest" \
    && rm /tmp/cmdline-tools.zip

# Install System Image (Android 13 / API 33 - Stable & Compatible with FF)
RUN yes | sdkmanager "platform-tools" "platforms;android-33" "system-images;android-33;google_apis;x86_64"

# Create 10 Android Virtual Devices (AVDs)
# We create them from ID 0 to 9
RUN for i in $(seq 0 9); do \
    avdmanager create avd -n "ff_bot_$i" -k "system-images;android-33;google_apis;x86_64" -f --device "Nexus 5"; \
done

# Install Python 3.10
RUN apt-get update && apt-get install -y python3 python3-pip \
    && rm -rf /var/lib/apt/lists/*

# Copy your bot code
COPY bot.py /app/bot.py
WORKDIR /app

# Install Python dependencies
RUN pip3 install --no-cache-dir python-telegram-bot requests

# Expose ADB port (for debugging if needed)
EXPOSE 5554

# Command to start all 10 emulators in background, wait for them, then start the bot
CMD ["/bin/bash", "-c", \
    "echo 'Starting 10 Emulators...' && \
    for i in $(seq 0 9); do \
        emulator -avd ff_bot_$i -no-audio -no-boot-anim -port $(($i * 2 + 5554)) & \
    done && \
    sleep 45 && \
    echo 'All emulators started. Launching Bot...' && \
    python3 bot.py"]
