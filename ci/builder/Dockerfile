# Builds both Android 10 and Android 16. Ubuntu 20.04 has the last GCC (9) that
# compiles the XA1's 4.4 kernel tools without changes.
FROM ubuntu:20.04

ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        bc \
        bison \
        build-essential \
        ca-certificates \
        cpio \
        curl \
        flex \
        g++-multilib \
        gcc-multilib \
        git \
        git-lfs \
        gnupg \
        gperf \
        imagemagick \
        kmod \
        lib32ncurses5-dev \
        lib32readline-dev \
        lib32z1-dev \
        libelf-dev \
        liblz4-tool \
        libncurses5 \
        libncurses5-dev \
        libsdl1.2-dev \
        libssl-dev \
        libxml2 \
        libxml2-utils \
        lzop \
        openssh-client \
        pngcrush \
        procps \
        python2 \
        python3 \
        rsync \
        schedtool \
        squashfs-tools \
        unzip \
        xsltproc \
        xxd \
        zip \
        zlib1g-dev \
    && ln -s /usr/bin/python2 /usr/local/bin/python \
    && rm -rf /var/lib/apt/lists/*

RUN curl -fsSL https://storage.googleapis.com/git-repo-downloads/repo \
        -o /usr/local/bin/repo \
    && chmod 0755 /usr/local/bin/repo

ENV LC_ALL=C
