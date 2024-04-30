#example to build dockerfile
# FROM osrf/ros:humble-ros-core AS base
# SHELL [ "/bin/bash" , "-c" ]

#######################################################
# Base Image Contains ROS Humble Compile tools and mavros#
#######################################################
FROM ros:humble-ros-core-jammy AS base

# install bootstrap tools
RUN apt-get update && apt-get install --no-install-recommends -y \
    build-essential \
    git \
    python3 \
    python3-pip \
    python3-colcon-common-extensions \
    python3-colcon-mixin \
    python3-rosdep \
    python3-vcstool \
    && rm -rf /var/lib/apt/lists/*

# setup colcon mixin and metadata
RUN colcon mixin add default \
      https://raw.githubusercontent.com/colcon/colcon-mixin-repository/master/index.yaml && \
    colcon mixin update && \
    colcon metadata add default \
      https://raw.githubusercontent.com/colcon/colcon-metadata-repository/master/index.yaml && \
    colcon metadata update 

# Install packages and perform clean-up in a single layer 
# Install vim and mavros
RUN apt-get update && \
    apt-get install -y vim ros-humble-mavros && \
    rm -rf /var/lib/apt/lists/* && \
    pip install casadi

# Download and install geographiclib datasets
RUN wget https://raw.githubusercontent.com/mavlink/mavros/master/mavros/scripts/install_geographiclib_datasets.sh && \
    chmod +x install_geographiclib_datasets.sh && \
    ./install_geographiclib_datasets.sh && \
    rm install_geographiclib_datasets.sh

SHELL [ "/bin/bash" , "-c" ]

# Configure environment
RUN echo "source /opt/ros/humble/setup.bash" >> /root/.bashrc

# Set up the entrypoint
COPY ./docker/coinhsl-archive-2022.12.02.tar.gz /
COPY ./docker/coinhsl-archive-2022.12.02.zip /

#unzip and untar the coinhsl and rename the folder to coinhsl
RUN gunzip coinhsl-archive-2022.12.02.tar.gz && \
    tar xf coinhsl-archive-2022.12.02.tar && \
    mv coinhsl-archive-2022.12.02 coinhsl && \
    git clone https://github.com/coin-or-tools/ThirdParty-HSL.git && \
    mv coinhsl /ThirdParty-HSL/ && \
    apt-get update && apt-get install -y \
    libblas-dev \
    liblapack-dev \
    libmetis-dev \
    gfortran \ 
    gpiod libgpiod-dev libgpiod2 \
    python3-libgpiod \ 
    && rm -rf /var/lib/apt/lists/* &&\
    cd ThirdParty-HSL && \
    ./configure -C && \
    make -j$(nproc-1) && \
    make install && \
    pip install pymavlink && \
    pip install pyserial && \
    pip install pyyaml && \
    pip install pandas && \
    pip install shapely && \
    pip install matplotlib && \
    pip install numba && \
    pip install scipy && 

# all the pip stuff should be in a virtual environment with a 
# requirements.txt file
RUN apt-get update && apt-get install -y \
    meson \
    ninja-build \
    pkg-config \
    gcc \
    g++ \
    systemd \
    && rm -rf /var/lib/apt/lists/* && \
    pip install meson && \
    git clone https://github.com/mavlink-router/mavlink-router.git && \
    cd mavlink-router && \
    git submodule update --init --recursive && \
    meson setup build . && \ 
    ninja -C build && \
    ninja -C build install 

COPY ./docker/entrypoint.sh /
ENTRYPOINT [ "/entrypoint.sh" ]

#######################################################
# Overlay Development Image #
#######################################################
FROM base AS develop

#Create an overlay workspace
RUN mkdir -p /develop_ws/src \
    && echo "source /opt/ros/humble/setup.bash" >> ~/.bashrc 

WORKDIR /develop_ws/src

RUN cd ../ \
    && colcon build --symlink-install \
    && source install/setup.bash  \
    && apt-get update && apt-get install -y tmux 

 # Set up the entrypoint
COPY ./docker/entrypoint.sh /
ENTRYPOINT [ "/entrypoint.sh" ]