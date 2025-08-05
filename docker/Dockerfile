FROM ubuntu:24.04 AS base

ARG USERNAME=devuser
ARG USER_UID=1000
ARG USER_GID=1000

RUN apt-get update && apt-get install -y --no-install-recommends apt-utils sudo && \
    echo 'debconf debconf/frontend select Noninteractive' | debconf-set-selections && \
    apt-get install -y -q && \
    rm -rf /var/lib/apt/lists/*

RUN apt-get update && \
    apt-get install -y \
        build-essential \
        python3-tk \
        python3-pip \
        cmake && \
    rm -rf /var/lib/apt/lists/*

RUN apt-get update && \
    apt-get install -y \
        tmux \
        ranger \
        wget \
        neovim \
        nano \
        htop \
        ninja-build \
        clang \
        iputils-ping \
        libopenblas-dev && \
        rm -rf /var/lib/apt/lists/*

RUN apt-get update && \
      apt-get upgrade -y && \
        rm -rf /var/lib/apt/lists/*

RUN pip3 install \
        numpy \
        scipy \
        lxml \
        argparse \
        pandas \
        numba \
        matplotlib \
        seaborn \
        tqdm \
        yaml-1.3 \
        pynput \
        vidgear \
        opencv-python \
        opencv-contrib-python \
        jinja2 \
        filterpy \
        drawsvg \
        jupyter \
        onnxruntime \
        ninja --break-system-packages

RUN pip3 install pytest hypothesis --break-system-packages

# RUN groupadd --gid $USER_GID $USERNAME
RUN usermod -l $USERNAME ubuntu && \
    usermod -d /home/$USERNAME -m $USERNAME && \
    groupmod -n $USERNAME ubuntu
RUN apt-get update \
    && apt-get install -y sudo wget \
    && echo $USERNAME ALL=\(root\) NOPASSWD:ALL > /etc/sudoers.d/$USERNAME \
    && chmod 0440 /etc/sudoers.d/$USERNAME \
    && apt-get autoremove -y \
    && apt-get clean -y \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /home/$USERNAME

USER $USERNAME
RUN sh -c "$(wget -O- https://github.com/deluan/zsh-in-docker/releases/download/v1.2.0/zsh-in-docker.sh)" -- \
    -p git \
    -p https://github.com/zsh-users/zsh-autosuggestions \
    -p https://github.com/zsh-users/zsh-completions \
    -p https://github.com/zsh-users/zsh-syntax-highlighting 


FROM base AS mppi-rl-build

# WORKDIR /home/$USERNAME/
# RUN git clone https://github.com/google/or-tools
# WORKDIR /home/$USERNAME/or-tools
# RUN git fetch --all --tags --prune
# RUN git checkout tags/v9.11 -b v9.11
# RUN cmake -S . -B build -DBUILD_DEPS=ON
# RUN cmake --build build --config Release --target all -j8 -v
# RUN sudo cmake --build build --config Release --target install -v

WORKDIR /home/$USERNAME/
RUN git clone https://github.com/haiot4105/multi-agent-nav-lib.git -b main
WORKDIR /home/$USERNAME/multi-agent-nav-lib
RUN pip install . --break-system-packages


RUN mkdir -p /home/$USERNAME/mppi-rl-project/src
RUN mkdir -p /home/$USERNAME/mppi-rl-project/experiments


COPY --chown=$USERNAME ./mppi-rl-src/mppi-rl /home/$USERNAME/mppi-rl-project/src
WORKDIR /home/$USERNAME/mppi-rl-project/src



# RUN pip3 install . -v


# FROM mppi-build AS mppi-ca-example

# WORKDIR /home/$USERNAME/mppi-ca-project/experiments/run

# ENTRYPOINT [ "jupyter", "notebook", "--no-browser", "--allow-root"]

FROM mppi-rl-build AS mppi-rl-dev

# WORKDIR /home/$USERNAME/mppi-ca-project/experiments/run
WORKDIR /home/$USERNAME/mppi-rl-project


ENTRYPOINT [ "/bin/zsh" ]



