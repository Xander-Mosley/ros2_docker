# syntax=docker/dockerfile:1

# ============================================================
# base: ROS 2 + MAVROS + common build/runtime dependencies
# ============================================================
FROM ardupilot/ardupilot-dev-ros:latest

ARG ROS_DISTRO=humble

ENV DEBIAN_FRONTEND=noninteractive \
    ROS_DISTRO=${ROS_DISTRO} \
    ROS_DOMAIN_ID=0 \
    DDS_AGENT_PORT=2019 \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=on \
    PIP_ROOT_USER_ACTION=ignore \
    PIP_BREAK_SYSTEM_PACKAGES=1

SHELL ["/bin/bash", "-o", "pipefail", "-c"]

# Make apt a little more tolerant of flaky DNS/network issues.
RUN echo 'Acquire::Retries "5";' > /etc/apt/apt.conf.d/80-retries && \
    echo 'Acquire::http::Timeout "30";' >> /etc/apt/apt.conf.d/80-retries && \
    echo 'Acquire::https::Timeout "30";' >> /etc/apt/apt.conf.d/80-retries

RUN rm -rf /var/lib/apt/lists/* && \
    apt-get update && \
    apt-get install -y --no-install-recommends \
        build-essential \
        git \
        wget \
        curl \
        vim \
        tmux \
        systemd \
        ca-certificates \
        python3 \
        python3-pip \
        python3-dev \
        python3-setuptools \
        python3-pkg-resources \
        python3-colcon-common-extensions \
        python3-colcon-mixin \
        python3-rosdep \
        python3-vcstool \
        python3-libgpiod \
        ros-${ROS_DISTRO}-mavros \
        ros-${ROS_DISTRO}-mavros-extras \
        ros-${ROS_DISTRO}-camera-ros \
        libblas-dev \
        liblapack-dev \
        libmetis-dev \
        gfortran \
        gpiod \
        libgpiod-dev \
        libgpiod2 \
        meson \
        ninja-build \
        pkg-config \
        gcc \
        g++ && \
    rm -rf /var/lib/apt/lists/*

# DO NOT freely upgrade setuptools.
# colcon-core requires setuptools < 80, and ROS/rosdep still expects pkg_resources.
RUN python3 -m pip install --no-cache-dir --upgrade "pip<26" wheel && \
    python3 -m pip install --no-cache-dir --force-reinstall "setuptools==65.5.1" && \
    /usr/bin/python3 - <<'PY' && \
    python3 - <<'PY'
import pkg_resources
print("pkg_resources OK")
PY
import pkg_resources
print("pkg_resources OK")
PY

RUN python3 -m pip install --no-cache-dir \
        casadi \
        pymavlink \
        pyserial \
        pyyaml \
        pandas \
        shapely \
        matplotlib \
        numba \
        scipy

# MAVROS GeographicLib datasets
RUN wget -q https://raw.githubusercontent.com/mavlink/mavros/master/mavros/scripts/install_geographiclib_datasets.sh && \
    chmod +x install_geographiclib_datasets.sh && \
    ./install_geographiclib_datasets.sh && \
    rm install_geographiclib_datasets.sh

RUN mkdir -p /develop_ws/src /root/ardu_ws/src

WORKDIR /develop_ws


# ============================================================
# hsl: heavy optimization layer
# ============================================================
FROM base AS hsl

COPY ./docker/coinhsl-archive-2022.12.02.tar.gz /

RUN cd / && \
    gunzip coinhsl-archive-2022.12.02.tar.gz && \
    tar xf coinhsl-archive-2022.12.02.tar && \
    mv coinhsl-archive-2022.12.02 coinhsl && \
    git clone https://github.com/coin-or-tools/ThirdParty-HSL.git && \
    mv /coinhsl /ThirdParty-HSL/ && \
    cd /ThirdParty-HSL && \
    ./configure -C && \
    make -j"$(nproc)" && \
    make install && \
    ldconfig


# ============================================================
# mavlink_router: build mavlink-router once
# ============================================================
FROM hsl AS mavlink_router

RUN cd / && \
    git clone https://github.com/mavlink-router/mavlink-router.git && \
    cd mavlink-router && \
    git submodule update --init --recursive && \
    meson setup build . && \
    ninja -C build && \
    ninja -C build install && \
    ldconfig

# ============================================================
# apdds: Micro-ROS Agent only
# ============================================================
FROM mavlink_router AS apdds

ARG ROS_DISTRO=humble
ARG MICRO_ROS_AGENT_REF=humble
ARG MICRO_ROS_AGENT_WS=/opt/micro_ros_agent_ws

ENV ROS_SETUP=/opt/ros/${ROS_DISTRO}/setup.bash \
    MICRO_ROS_AGENT_WS=${MICRO_ROS_AGENT_WS}

WORKDIR /opt

RUN mkdir -p "${MICRO_ROS_AGENT_WS}/src" \
    && git clone \
        --depth 1 \
        --branch "${MICRO_ROS_AGENT_REF}" \
        https://github.com/micro-ROS/micro_ros_msgs.git \
        "${MICRO_ROS_AGENT_WS}/src/micro_ros_msgs" \
    && git clone \
        --depth 1 \
        --branch "${MICRO_ROS_AGENT_REF}" \
        https://github.com/micro-ROS/micro-ROS-Agent.git \
        "${MICRO_ROS_AGENT_WS}/src/micro_ros_agent" \
    && source "${ROS_SETUP}" \
    && cd "${MICRO_ROS_AGENT_WS}" \
    && colcon build \
        --merge-install \
        --packages-up-to micro_ros_agent \
        --event-handlers console_direct+ \
        --cmake-args \
            -DCMAKE_BUILD_TYPE=Release \
            -DMICROROSAGENT_SUPERBUILD=ON \
    && rm -rf \
        "${MICRO_ROS_AGENT_WS}/build" \
        "${MICRO_ROS_AGENT_WS}/log"

RUN source "${ROS_SETUP}" \
    && source "${MICRO_ROS_AGENT_WS}/install/setup.bash" \
    && ros2 pkg list | grep micro_ros_agent

WORKDIR /workspace


# ============================================================
# develop: final dev image
# ============================================================
FROM apdds AS develop

ARG ROS_DISTRO=humble

ENV ROS_DISTRO=${ROS_DISTRO} \
    MICRO_ROS_AGENT_WS=/opt/micro_ros_agent_ws \
    BASH_ENV=/usr/local/bin/ros_env.sh

WORKDIR /develop_ws

RUN source "/opt/ros/${ROS_DISTRO}/setup.bash" && \
    colcon build --symlink-install || true

COPY ./docker/entrypoint.sh /entrypoint.sh
COPY ./useful_shell_scripts/run_mavros_router.sh /run_mavros_router.sh
COPY ./useful_shell_scripts/run_live.sh /run_live.sh

RUN chmod +x /entrypoint.sh /run_mavros_router.sh /run_live.sh

# This file is sourced by:
# - the container entrypoint
# - non-interactive bash through BASH_ENV
# - interactive shells through /root/.bashrc and /etc/bash.bashrc
RUN cat > /usr/local/bin/ros_env.sh <<'EOF'
#!/usr/bin/env bash

if [ -f "/opt/ros/${ROS_DISTRO}/setup.bash" ]; then
    source "/opt/ros/${ROS_DISTRO}/setup.bash"
fi

if [ -f "/opt/micro_ros_agent_ws/install/setup.bash" ]; then
    source "/opt/micro_ros_agent_ws/install/setup.bash"
fi

if [ -f "/develop_ws/install/setup.bash" ]; then
    source "/develop_ws/install/setup.bash"
fi
EOF

RUN chmod +x /usr/local/bin/ros_env.sh && \
    echo 'source /usr/local/bin/ros_env.sh' >> /root/.bashrc && \
    echo 'source /usr/local/bin/ros_env.sh' >> /etc/bash.bashrc

RUN cat > /entrypoint.sh <<'EOF'
#!/usr/bin/env bash
set -e

source /usr/local/bin/ros_env.sh

exec "$@"
EOF

RUN chmod +x /entrypoint.sh

ENTRYPOINT ["/entrypoint.sh"]

EXPOSE 2019/udp

CMD ["bash", "-lc", "sleep infinity"]