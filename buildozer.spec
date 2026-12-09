name: Android APK Derle

on:
  push:
    branches: [ "main", "ana" ]
  workflow_dispatch:

jobs:
  build:
    runs-on: ubuntu-22.04

    steps:
      - name: Depoyu Kopyala
        uses: actions/checkout@v4

      - name: Python Kur
        uses: actions/setup-python@v5
        with:
          python-version: '3.10'

      - name: Gerekli Sistem Paketlerini Kur
        run: |
          sudo apt-get update
          sudo apt-get install -y build-essential git zip unzip openjdk-17-jdk python3-pip autoconf libtool pkg-config zlib1g-dev libncurses5-dev libncursesw5-dev libtinfo5 cmake libffi-dev libssl-dev automake

      - name: Buildozer ve Stabil Build-Tools Kur
        run: |
          pip install --upgrade pip
          pip install buildozer==1.5.0 cython==0.29.36 virtualenv
          mkdir -p ~/.buildozer/android/platform
          cp -r $ANDROID_HOME ~/.buildozer/android/platform/android-sdk
          yes | ~/.buildozer/android/platform/android-sdk/cmdline-tools/latest/bin/sdkmanager "build-tools;34.0.0"

      - name: APK Oluştur
        run: |
          yes | buildozer -v android debug

      - name: APK Dosyasını Yükle
        uses: actions/upload-artifact@v4
        with:
          name: Alis-AI-APK
          path: bin/*.apk
          
